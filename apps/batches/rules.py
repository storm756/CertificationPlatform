"""Batch business rules as plain functions (architecture 7.1)."""

from datetime import timedelta

from django.db.models import Exists, OuterRef, Q

from .models import BatchStatus, Enrolment

UNVERIFIED_SEAT_HOURS = 48


def seats_used(batch, now) -> int:
    """Every enrolment holds a seat, except a self-registration left unverified for 48 hours.

    Only the public sign-up form records the privacy-notice consent, so that marks a
    self-registration. People a mentor, admin or import added never verify an email and
    always hold their seat.
    """
    from allauth.account.models import EmailAddress

    from apps.accounts.models import ConsentRecord

    verified = EmailAddress.objects.filter(user=OuterRef("user"), verified=True)
    self_registered = ConsentRecord.objects.filter(user=OuterRef("user"), purpose="privacy_notice")
    cutoff = now - timedelta(hours=UNVERIFIED_SEAT_HOURS)
    return (
        Enrolment.objects.filter(batch=batch)
        .filter(Exists(verified) | Q(joined_at__gte=cutoff) | ~Exists(self_registered))
        .count()
    )


def is_accepting(batch, now) -> bool:
    if batch.status != BatchStatus.ACTIVE or not batch.accepting:
        return False
    if batch.opens_at and batch.opens_at > now:
        return False
    if batch.closes_at and now >= batch.closes_at:
        return False
    return seats_used(batch, now) < batch.seat_limit


def accepting_batches(now):
    """Every batch that passes is_accepting, for the registration dropdown."""
    from .models import Batch

    candidates = Batch.objects.filter(status=BatchStatus.ACTIVE, accepting=True)
    return [b for b in candidates if is_accepting(b, now)]
