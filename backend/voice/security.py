import os

from twilio.request_validator import RequestValidator


def from_twilio(url, params, signature):
    validator = RequestValidator(os.environ["TWILIO_AUTH_TOKEN"])
    return validator.validate(url, params, signature)