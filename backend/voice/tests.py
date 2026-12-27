from unittest.mock import patch

from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase

from calls.models import Message
from config.asgi import application


class VoiceSocketTests(TransactionTestCase):
    async def test_prompt_gets_reply(self):
        with patch("voice.consumers.generate_reply", return_value="Hello there."):
            ws = WebsocketCommunicator(application, "/ws/voice/")
            await ws.connect()
            await ws.send_json_to({"type": "setup", "callSid": "CA1", "from": "+10000000000"})
            await ws.send_json_to({"type": "prompt", "voicePrompt": "Hi", "last": True})
            reply = await ws.receive_json_from(timeout=5)
            self.assertEqual(reply["token"], "Hello there.")
            self.assertEqual(await Message.objects.acount(), 2)
            await ws.disconnect()