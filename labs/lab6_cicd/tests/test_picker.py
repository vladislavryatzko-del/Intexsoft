import pytest

from topic_picker import AllTopicsUsedError, TopicPicker

TOPICS = ["Alpha", "Beta", "Gamma", "Delta"]


def test_pick_returns_topic_from_list():
    assert TopicPicker(TOPICS, seed=1).pick() in TOPICS


def test_same_seed_gives_same_sequence():
    a = TopicPicker(TOPICS, seed=42)
    b = TopicPicker(TOPICS, seed=42)
    assert [a.pick() for _ in TOPICS] == [b.pick() for _ in TOPICS]


def test_different_seeds_can_give_different_sequences():
    sequences = {tuple(TopicPicker(TOPICS, seed=s).pick_many(4)) for s in range(10)}
    assert len(sequences) > 1


def test_no_repeats_until_exhausted():
    p = TopicPicker(TOPICS, seed=7)
    picked = [p.pick() for _ in TOPICS]
    assert sorted(picked) == sorted(TOPICS)


def test_exhausted_raises():
    p = TopicPicker(["only"], seed=0)
    p.pick()
    with pytest.raises(AllTopicsUsedError):
        p.pick()


def test_empty_topic_list_raises():
    with pytest.raises(AllTopicsUsedError):
        TopicPicker([]).pick()


def test_blacklist_is_never_picked():
    p = TopicPicker(TOPICS, blacklist=["Beta", "Delta"], seed=3)
    assert sorted(p.pick_many(2)) == ["Alpha", "Gamma"]
    with pytest.raises(AllTopicsUsedError):
        p.pick()


def test_blacklist_ignores_case_and_extra_spaces():
    p = TopicPicker(["Hello World", "Other"], blacklist=["  hello   WORLD "], seed=0)
    assert p.available() == ["Other"]


def test_all_blacklisted_raises():
    with pytest.raises(AllTopicsUsedError):
        TopicPicker(TOPICS, blacklist=TOPICS).pick()


def test_duplicates_and_blank_topics_are_ignored():
    p = TopicPicker(["A", "a", " A ", "", "   ", "B"])
    assert p.available() == ["A", "B"]


def test_remaining_decreases():
    p = TopicPicker(TOPICS, seed=1)
    assert p.remaining == 4
    p.pick()
    assert p.remaining == 3


def test_ban_removes_topic_from_pool_even_if_not_picked_yet():
    p = TopicPicker(TOPICS, seed=1)
    p.ban("alpha")
    assert "Alpha" not in p.available()


def test_ban_then_unban_restores_topic():
    p = TopicPicker(TOPICS)
    p.ban("Alpha")
    p.unban("ALPHA")
    assert "Alpha" in p.available()


def test_reset_allows_topics_again_but_keeps_blacklist():
    p = TopicPicker(TOPICS, blacklist=["Beta"], seed=5)
    p.pick_many(3)
    assert p.remaining == 0
    p.reset()
    assert sorted(p.available()) == ["Alpha", "Delta", "Gamma"]


def test_pick_many_returns_distinct_topics():
    out = TopicPicker(TOPICS, seed=9).pick_many(3)
    assert len(set(out)) == 3


def test_pick_many_too_many_does_not_change_state():
    p = TopicPicker(TOPICS, seed=9)
    with pytest.raises(AllTopicsUsedError):
        p.pick_many(5)
    assert p.remaining == 4


def test_pick_many_negative_raises():
    with pytest.raises(ValueError):
        TopicPicker(TOPICS).pick_many(-1)


def test_pick_many_zero_returns_empty():
    assert TopicPicker(TOPICS).pick_many(0) == []


def test_input_iterable_is_not_mutated():
    topics = list(TOPICS)
    TopicPicker(topics, seed=1).pick_many(4)
    assert topics == TOPICS
