from django.core.management.base import BaseCommand

from agent.llm import generate_reply


class Command(BaseCommand):
    help = "Talk to the agent in the terminal."

    def handle(self, *args, **options):
        history = []
        self.stdout.write("Type 'bye' to stop.")

        while True:
            text = input("Student: ").strip()
            if text.lower() == "bye":
                break
            if not text:
                continue

            history.append({"role": "user", "content": text})
            reply = generate_reply(history)
            history.append({"role": "assistant", "content": reply})
            self.stdout.write(f"Agent: {reply}")