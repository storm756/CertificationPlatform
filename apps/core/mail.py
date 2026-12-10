"""The mail backend: drops recipients at `.invalid` addresses before handing mail to the real one.

Learners imported for a direct certificate get a placeholder address at `direct.invalid`
(apps/certificates/direct.py). `.invalid` can never resolve, but this makes sure nothing is even
attempted: a message whose every recipient is a placeholder is not sent at all.
"""

from django.conf import settings
from django.core.mail import get_connection
from django.core.mail.backends.base import BaseEmailBackend


def deliverable(address: str) -> bool:
    return not address.strip().rstrip(">").lower().endswith(".invalid")


def keep_deliverable(message) -> bool:
    """Strip placeholder recipients from a message in place. False if nobody is left."""
    message.to = [a for a in message.to if deliverable(a)]
    message.cc = [a for a in message.cc if deliverable(a)]
    message.bcc = [a for a in message.bcc if deliverable(a)]
    return bool(message.to or message.cc or message.bcc)


class SkipPlaceholderBackend(BaseEmailBackend):
    def __init__(self, fail_silently=False, **kwargs):
        super().__init__(fail_silently=fail_silently)
        self.inner = get_connection(
            settings.EMAIL_INNER_BACKEND, fail_silently=fail_silently, **kwargs
        )

    def open(self):
        return self.inner.open()

    def close(self):
        return self.inner.close()

    def send_messages(self, email_messages):
        kept = [m for m in email_messages if keep_deliverable(m)]
        return self.inner.send_messages(kept) if kept else 0
