"""The Programme page's numbers, computed from the database and cached for 10 minutes."""

from decimal import Decimal

from django.core.cache import cache

from apps.core import languages
from apps.results.policy import round1

CACHE_KEY = "library:programme-stats"
# Below this many learners an average could give away one person's score, so it is not shown.
MIN_LEARNERS_FOR_GAIN = 10


def mean_gain(gains: list[Decimal]) -> Decimal | None:
    if len(gains) < MIN_LEARNERS_FOR_GAIN:
        return None
    return round1(sum(gains) / len(gains))


def _learners():
    from apps.accounts.models import Role, User, UserStatus

    return User.objects.filter(role=Role.LEARNER).exclude(status=UserStatus.DISABLED)


def _knowledge_gains() -> list[Decimal]:
    from apps.assessments.models import Attempt, ProgrammeAssessmentKind
    from apps.results.insights import SUBMITTED, knowledge_gain

    finished = Attempt.objects.filter(
        status__in=SUBMITTED, programme_assessment__kind=ProgrammeAssessmentKind.FINAL
    ).values("user_id")
    gains = (knowledge_gain(user) for user in _learners().filter(pk__in=finished))
    return [gain for gain in gains if gain is not None]


def _counted() -> dict:
    from apps.certificates.models import Certificate, CertificateStatus

    return {
        "learners": _learners().count(),
        "certified": Certificate.objects.filter(status=CertificateStatus.ISSUED).count(),
        "gain": mean_gain(_knowledge_gains()),
    }


def programme_stats() -> dict:
    numbers = cache.get(CACHE_KEY)
    if numbers is None:
        numbers = _counted()
        cache.set(CACHE_KEY, numbers, 600)
    return {**numbers, "languages": len(languages.enabled_languages())}
