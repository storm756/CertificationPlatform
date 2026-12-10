"""The homepage's "learners so far" counter: real, rounded down, hidden while small."""

import pytest
from django.core.cache import cache

from apps.accounts.models import Role, User, UserStatus
from apps.core.views import LEARNER_COUNT_CACHE, shown_learner_count

pytestmark = pytest.mark.django_db


def _learners(n):
    User.objects.bulk_create(
        [
            User(email=f"l{i}@example.com", email_normalized=f"l{i}@example.com", role=Role.LEARNER)
            for i in range(n)
        ]
    )


@pytest.mark.parametrize(
    ("count", "shown"),
    [(0, None), (49, None), (50, 50), (57, 50), (99, 90), (100, 100), (149, 100), (257, 250)],
)
def test_the_count_is_rounded_down_and_hidden_while_small(count, shown):
    cache.set(LEARNER_COUNT_CACHE, count)
    assert shown_learner_count() == shown


def test_only_learners_who_are_not_disabled_count(make_user):
    _learners(55)
    make_user(role=Role.MENTOR)
    make_user(role=Role.ADMIN)
    User.objects.filter(email="l0@example.com").update(status=UserStatus.DISABLED)
    cache.delete(LEARNER_COUNT_CACHE)
    assert shown_learner_count() == 50
    assert cache.get(LEARNER_COUNT_CACHE) == 54


def test_the_homepage_shows_the_number_without_javascript(client):
    cache.set(LEARNER_COUNT_CACHE, 257)
    html = client.get("/").content.decode()
    assert 'data-count-to="250">250+</strong>' in html
    assert "learners have joined so far" in html


def test_the_homepage_hides_it_while_small(client):
    cache.set(LEARNER_COUNT_CACHE, 12)
    assert "data-count-to" not in client.get("/").content.decode()
