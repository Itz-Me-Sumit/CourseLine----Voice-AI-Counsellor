import re

from courses.models import Course

MAX_INPUT_CHARS = 500
FALLBACK = "Let me not guess the fee. A human counsellor can confirm it for you."


def clean_input(text):
    return text.strip()[:MAX_INPUT_CHARS]


def check_reply(reply):
    """Block replies that quote a fee we do not have."""
    fees = Course.objects.filter(is_active=True).values_list("fees", flat=True)
    allowed = {int(fee) for fee in fees}
    for amount in re.findall(r"(\d[\d,]*)(?:\.\d+)?\s*rupees", reply, re.IGNORECASE):
        if int(amount.replace(",", "")) not in allowed:
            return FALLBACK
    return reply