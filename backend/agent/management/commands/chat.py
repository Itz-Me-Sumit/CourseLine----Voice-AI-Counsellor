from django.core.management.base import BaseCommand

from agent.llm import generate_reply, save_details

import uuid

from agent.guardrails import check_reply, clean_input

from calls.models import Call, Lead, Message

class Command(BaseCommand):
    help = "Talk to the agent in the terminal."

    def handle(self, *args, **options):
        history = []

        lead, _ = Lead.objects.get_or_create(phone="+910000000000")
        call = Call.objects.create(lead=lead, call_sid=f"CHAT-{uuid.uuid4().hex}")

        self.stdout.write("Type 'bye' to stop.")

        while True:
            text = clean_input(input("Student: "))
            if text.lower() == "bye":
                break
            if not text:
                continue

            history.append({"role": "user", "content": text})
            reply = check_reply(generate_reply(history, call))
            Message.objects.create(call=call, speaker="caller", text=text)
            Message.objects.create(call=call, speaker="agent", text=reply)
            history.append({"role": "assistant", "content": reply})
            self.stdout.write(f"Agent: {reply}")
            save_details(history, call)