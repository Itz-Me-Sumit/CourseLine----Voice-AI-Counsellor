import os
from unittest.mock import patch

from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase
from twilio.request_validator import RequestValidator

from calls.models import Message
from config.asgi import application


def signed_headers():
    url = f"wss://{os.environ['PUBLIC_HOST']}/ws/voice/"
    validator = RequestValidator(os.environ["TWILIO_AUTH_TOKEN"])
    signature = validator.compute_signature(url, {})
    return [(b"x-twilio-signature", signature.encode())]


class VoiceSocketTests(TransactionTestCase):
    def setUp(self):
        patcher = patch("voice.consumers.save_details")
        patcher.start()
        self.addCleanup(patcher.stop)

    async def test_unsigned_connection_is_rejected(self):
        ws = WebsocketCommunicator(application, "/ws/voice/")
        connected, _ = await ws.connect()
        self.assertFalse(connected)

    async def test_prompt_gets_reply(self):
        with patch("voice.consumers.generate_reply", return_value="Hello there."):
            ws = WebsocketCommunicator(application, "/ws/voice/", headers=signed_headers())
            connected, _ = await ws.connect()
            self.assertTrue(connected)
            await ws.send_json_to({"type": "setup", "callSid": "CA1", "from": "+10000000000"})
            await ws.send_json_to({"type": "prompt", "voicePrompt": "Hi", "last": True})
            reply = await ws.receive_json_from(timeout=5)
            self.assertEqual(reply["token"], "Hello there.")
            self.assertEqual(await Message.objects.acount(), 2)
            await ws.disconnect()
    async def test_llm_failure_gives_fallback(self):
        with patch("voice.consumers.generate_reply", side_effect=RuntimeError):
            ws = WebsocketCommunicator(application, "/ws/voice/", headers=signed_headers())
            await ws.connect()
            await ws.send_json_to({"type": "setup", "callSid": "CA2", "from": "+10000000000"})
            await ws.send_json_to({"type": "prompt", "voicePrompt": "Hi", "last": True})
            reply = await ws.receive_json_from(timeout=5)
            self.assertIn("Sorry", reply["token"])
            await ws.disconnect()
            