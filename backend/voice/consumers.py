import asyncio
from functools import partial

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from agent.guardrails import check_reply, clean_input
from agent.llm import generate_reply, save_details, summarize
from calls.models import Call, Lead, Message
import os
from .security import from_twilio
import logging

from django.utils import timezone

logger = logging.getLogger(__name__)


class VoiceConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.call = None
        self.history = []
        self.capture = None
        headers = dict(self.scope["headers"])
        signature = headers.get(b"x-twilio-signature", b"").decode()
        url = f"wss://{os.environ['PUBLIC_HOST']}/ws/voice/"
        if not from_twilio(url, {}, signature):
            await self.close()
            return
        await self.accept()

    async def receive_json(self, data):
        if data["type"] == "setup":
            self.call = await self.start_call(data["from"], data["callSid"])
        elif data["type"] == "prompt" and data.get("last") and self.call:
            try:
                reply = await self.answer(clean_input(data["voicePrompt"]))
            except Exception:
                logger.exception("Agent reply failed")
                reply = "Sorry, I had a problem. Please say that again."
            await self.send_json({"type": "text", "token": reply, "last": True})
            self.capture = asyncio.create_task(self.save_lead(self.capture, list(self.history)))

    async def save_lead(self, previous, history):
        if previous:
            await previous  # keep the saves of one call in order
        try:
            await database_sync_to_async(save_details, thread_sensitive=False)(history, self.call)
        except Exception:
            logger.exception("Saving lead details failed")

    @database_sync_to_async
    def start_call(self, phone, call_sid):
        lead, _ = Lead.objects.get_or_create(phone=phone)
        return Call.objects.create(lead=lead, call_sid=call_sid)

    # Own thread for each reply, so one slow call does not block the others
    @partial(database_sync_to_async, thread_sensitive=False)
    def answer(self, text):
        self.history.append({"role": "user", "content": text})
        reply = check_reply(generate_reply(self.history, self.call))
        self.history.append({"role": "assistant", "content": reply})
        Message.objects.create(call=self.call, speaker="caller", text=text)
        Message.objects.create(call=self.call, speaker="agent", text=reply)
        return reply
    async def disconnect(self, code):
        if self.call:
            await Call.objects.filter(pk=self.call.pk).aupdate(ended_at=timezone.now())
        if self.capture:
            await self.capture
        if self.call and self.history:
            try:
                text = await database_sync_to_async(summarize, thread_sensitive=False)(self.history)
                if text:
                    await Call.objects.filter(pk=self.call.pk).aupdate(summary=text)
            except Exception:
                logger.exception("Call summary failed")
