import os

from django.http import HttpResponse, HttpResponseForbidden
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from twilio.twiml.voice_response import Connect, VoiceResponse

from .security import from_twilio


@csrf_exempt  # Twilio cannot send a CSRF token; the signature protects this
@require_POST
def incoming_call(request):
    host = os.environ["PUBLIC_HOST"]
    signature = request.headers.get("X-Twilio-Signature", "")
    if not from_twilio(f"https://{host}{request.path}", request.POST.dict(), signature):
        return HttpResponseForbidden()

    notice = "This call is saved. "
    if os.environ.get("DEMO_SEES_LIVE_CALLS") == "True":
        notice = ("This is a demo line. The call is saved and shown to reviewers, "
                  "so please do not share private details. ")

    connect = Connect()
    connect.conversation_relay(
        url=f"wss://{host}/ws/voice/",
        welcome_greeting="Hello, I am the AI counsellor of CourseLine. "
                         f"{notice}How can I help you?",
    )
    response = VoiceResponse()
    response.append(connect)
    return HttpResponse(str(response), content_type="text/xml")