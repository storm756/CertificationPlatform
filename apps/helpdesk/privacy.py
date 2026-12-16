"""Keep secrets out of the help desk: redact free text, refuse card and Aadhaar numbers.

Citizens in a panic paste OTPs, card numbers and account numbers. We never want them stored, so
free text is redacted before it is saved, and reference fields refuse card / Aadhaar shapes.
"""

import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

NUMBER_MASK = "[number removed]"
SECRET_MASK = "[removed]"  # noqa: S105 (a mask, not a password)

# 8 or more digits, optionally split by spaces or dashes: account, card, Aadhaar, phone numbers.
_DIGIT_RUN = re.compile(r"(?<![^\W\d_])(?:\d[ \-]?){7,}\d(?![^\W\d_])")
# "OTP is 1234", "pin: 4321", "password = hunter2": mask the value that follows the word.
_SECRET = re.compile(
    r"\b(otp|o\.t\.p|m?pin|upi\s+pin|cvv|cvc|password|passcode|passwd)\b"
    r"(\s*(?:is|was|=|:|-)?\s*)"
    r"(\S+)",
    re.IGNORECASE,
)


def redact(text: str) -> str:
    if not text:
        return text
    text = _SECRET.sub(lambda m: f"{m.group(1)}{m.group(2)}{SECRET_MASK}", text)
    return _DIGIT_RUN.sub(NUMBER_MASK, text)


def _luhn_ok(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2:
            n = n * 2 - 9 if n > 4 else n * 2
        total += n
    return total % 10 == 0


_V_D = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
    [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
    [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
    [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
    [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
]
_V_P = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
]


def _verhoeff_ok(digits: str) -> bool:
    check = 0
    for i, ch in enumerate(reversed(digits)):
        check = _V_D[check][_V_P[i % 8][int(ch)]]
    return check == 0


def looks_like_card(digits: str) -> bool:
    return len(digits) in (15, 16, 19) and _luhn_ok(digits)


def looks_like_aadhaar(digits: str) -> bool:
    return len(digits) == 12 and digits[0] not in "01" and _verhoeff_ok(digits)


_REFERENCE_OK = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 /\-_.]{1,39}$")


def clean_reference(value: str) -> str:
    """Official reference numbers are kept as typed, but never a card or Aadhaar number."""
    value = (value or "").strip()
    if not _REFERENCE_OK.match(value):
        raise ValidationError(_("Use letters, digits, spaces, / or - only (2 to 40 characters)."))
    digits = re.sub(r"[ \-]", "", value)
    if digits.isdigit() and (looks_like_card(digits) or looks_like_aadhaar(digits)):
        raise ValidationError(
            _("This looks like a card or Aadhaar number. Never record those here.")
        )
    return value
