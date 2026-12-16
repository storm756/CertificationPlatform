from ._hosted import *  # noqa: F403
from .base import *  # noqa: F403
from .sentry import init_sentry

TRANSLATION_DRAFTS_IN_ASSESSMENTS = True  # reviewers check drafts live; never on prod
SECURE_HSTS_SECONDS = 300  # short while we are still testing
init_sentry(SENTRY_DSN, environment="staging")  # noqa: F405
HELPDESK_DRILLS_ALLOWED = True  # tabletop drills seed fake cases (never on prod)
