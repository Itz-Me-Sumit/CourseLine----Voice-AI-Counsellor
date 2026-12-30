import asyncio
import os
import time
import uuid

from channels.testing import WebsocketCommunicator
from django.core.management.base import BaseCommand
from twilio.request_validator import RequestValidator

from config.asgi import application


class Command(BaseCommand):
    help = "Type as the caller. Talks to the voice WebSocket the way Twilio does."

    def handle(self, *args, **options):
        asyncio.run(self.call())

    async def call(self):
        url = f"wss://{os.environ['PUBLIC_HOST']}/ws/voice/"
        signature = RequestValidator(os.environ["TWILIO_AUTH_TOKEN"]).compute_signature(url, {})
        socket = WebsocketCommunicator(
            application, "/ws/voice/", headers=[(b"x-twilio-signature", signature.encode())]
        )
        connected, _ = await socket.connect()
        if not connected:
            self.stderr.write("Connection rejected. Check PUBLIC_HOST and TWILIO_AUTH_TOKEN.")
            return

        await socket.send_json_to(
            {"type": "setup", "callSid": f"SIM-{uuid.uuid4().hex}", "from": "+910000000002"}
        )
        self.stdout.write("Call started. Type 'bye' to hang up.")
        while True:
            text = input("Caller: ").strip()
            if text.lower() == "bye":
                break
            if not text:
                continue
            start = time.perf_counter()
            await socket.send_json_to({"type": "prompt", "voicePrompt": text, "last": True})
            reply = await socket.receive_json_from(timeout=60)
            seconds = time.perf_counter() - start
            self.stdout.write(f"Agent ({seconds:.1f}s): {reply['token']}")
        await socket.disconnect(timeout=30)  # let the last save finish
