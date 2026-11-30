"""Тесты ленты сообщений учебной группы (pytest)."""
import dataclasses
from datetime import datetime, timedelta, timezone

import pytest

from group_feed import GroupFeed, Message


def make_feed(*texts, author="alice"):
    feed = GroupFeed()
    for t in texts:
        feed.add(author, t)
    return feed


# ======================= A. тесты по постановке (этап 2) =======================
def test_empty_feed_last_returns_empty():
    assert list(GroupFeed().last(5)) == []


def test_empty_feed_search_returns_empty():
    assert list(GroupFeed().search("abc")) == []


def test_len():
    assert len(make_feed("a", "b", "c")) == 3


def test_add_returns_message_with_incrementing_ids():
    feed = GroupFeed()
    m1, m2 = feed.add("alice", "hi"), feed.add("bob", "hello")
    assert (m1.id, m2.id) == (1, 2)
    assert (m1.author, m1.text) == ("alice", "hi")


def test_last_returns_latest_in_chronological_order():
    feed = make_feed("m1", "m2", "m3", "m4")
    assert [m.text for m in feed.last(2)] == ["m3", "m4"]


def test_last_n_greater_than_size_returns_all():
    assert [m.text for m in make_feed("a", "b").last(10)] == ["a", "b"]


def test_last_zero_returns_empty():
    assert list(make_feed("a", "b").last(0)) == []


def test_last_negative_raises():
    with pytest.raises(ValueError):
        make_feed("a").last(-1)


def test_search_finds_substring():
    feed = make_feed("Сдаём лабу в пятницу", "Привет", "Лаба 9 готова")
    assert [m.text for m in feed.search("лаб")] == ["Сдаём лабу в пятницу", "Лаба 9 готова"]


def test_search_is_case_insensitive_cyrillic():
    assert [m.text for m in make_feed("Дедлайн завтра").search("ДЕДЛАЙН")] == ["Дедлайн завтра"]


def test_search_no_match_returns_empty():
    assert list(make_feed("abc").search("xyz")) == []


def test_search_keeps_chronological_order():
    feed = make_feed("x1", "y", "x2")
    assert [m.text for m in feed.search("x")] == ["x1", "x2"]


# ================= B. тесты по итогам AI-ревью (этап 4) =================
@pytest.mark.parametrize("author,text", [("alice", ""), ("alice", "   "), ("", "hi"), ("  ", "hi"), (None, "hi"), ("alice", None), ("alice", 42)])
def test_add_rejects_blank_or_non_string(author, text):
    feed = GroupFeed()
    with pytest.raises(ValueError):
        feed.add(author, text)
    assert len(feed) == 0


def test_add_text_length_limit():
    feed = GroupFeed()
    assert feed.add("a", "x" * 2000)
    with pytest.raises(ValueError):
        feed.add("a", "x" * 2001)


def test_failed_add_does_not_consume_id():
    feed = GroupFeed()
    feed.add("a", "ok")
    with pytest.raises(ValueError):
        feed.add("a", "")
    assert feed.add("a", "next").id == 2


def test_author_is_trimmed():
    assert GroupFeed().add("  alice ", "hi").author == "alice"


def test_message_is_immutable():
    msg = GroupFeed().add("a", "hi")
    with pytest.raises(dataclasses.FrozenInstanceError):
        msg.text = "подделано"


def test_last_and_search_return_tuples():
    feed = make_feed("a", "b")
    assert isinstance(feed.last(2), tuple) and isinstance(feed.search("a"), tuple)


@pytest.mark.parametrize("bad", [-1, True, 1.5, "3", None])
def test_last_rejects_invalid_n(bad):
    with pytest.raises(ValueError):
        make_feed("a").last(bad)


def test_search_casefold_not_just_lower():
    assert len(make_feed("Straße 5").search("STRASSE")) == 1


def test_search_ignores_unicode_normalization_form():
    import unicodedata

    composed = "caf\u00e9"
    decomposed = unicodedata.normalize("NFD", composed)
    assert composed != decomposed
    assert len(make_feed(decomposed).search(composed)) == 1
    assert len(make_feed(composed).search(decomposed)) == 1


@pytest.mark.parametrize("q", ["", "   ", None])
def test_search_blank_query_raises(q):
    with pytest.raises(ValueError):
        make_feed("a").search(q)


def test_search_query_is_trimmed():
    assert len(make_feed("привет всем").search("  привет ")) == 1


def test_search_limit_returns_latest_matches_in_chronological_order():
    feed = make_feed("x1", "y", "x2", "x3")
    assert [m.text for m in feed.search("x", limit=2)] == ["x2", "x3"]


def test_search_limit_larger_than_matches():
    assert [m.text for m in make_feed("x1", "y").search("x", limit=10)] == ["x1"]


@pytest.mark.parametrize("bad", [0, -1, True, 1.5])
def test_search_rejects_invalid_limit(bad):
    with pytest.raises(ValueError):
        make_feed("x").search("x", limit=bad)


def test_clock_injection_controls_created_at():
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    ticks = iter(t0 + timedelta(minutes=i) for i in range(2))
    feed = GroupFeed(clock=lambda: next(ticks))
    assert feed.add("a", "1").created_at == t0
    assert feed.add("a", "2").created_at == t0 + timedelta(minutes=1)


def test_default_clock_is_timezone_aware_utc():
    created = GroupFeed().add("a", "hi").created_at
    assert created.tzinfo is not None and created.utcoffset() == timedelta(0)


def test_search_does_not_mutate_feed():
    feed = make_feed("a", "b")
    feed.search("a")
    feed.last(1)
    assert len(feed) == 2


def test_message_type():
    assert isinstance(GroupFeed().add("a", "hi"), Message)
