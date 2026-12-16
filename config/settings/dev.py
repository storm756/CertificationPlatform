from .base import *  # noqa: F403

DEBUG = True
ALLOWED_HOSTS = ["*"]
EMAIL_BACKEND = "apps.core.mail.SkipPlaceholderBackend"  # drops .invalid placeholders (D38)
EMAIL_INNER_BACKEND = "django.core.mail.backends.smtp.EmailBackend"  # Mailpit in compose.dev.yml
HELPDESK_DRILLS_ALLOWED = True  # tabletop drills seed fake cases (never on prod)
