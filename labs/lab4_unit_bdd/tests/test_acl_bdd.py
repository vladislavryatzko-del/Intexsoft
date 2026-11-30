"""Привязка Gherkin-сценариев (features/acl.feature) к Python через pytest-bdd."""
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from main import can_read, can_write, grant

scenarios(str(Path(__file__).parent.parent / "features" / "acl.feature"))


@pytest.fixture
def ctx():
    """Общий контекст сценария: владелец, ACL и пойманная ошибка."""
    return {"owner": None, "acl": None, "error": None}


@given(parsers.parse('документ владельца "{owner}" с пустым ACL'))
def _doc(ctx, owner):
    ctx["owner"], ctx["acl"] = owner, {}


@given(parsers.parse('пользователю "{user}" выдана роль "{role}"'))
def _given_grant(ctx, user, role):
    grant(ctx["acl"], role, user)


@given(parsers.parse('пользователь "{user}" не может писать в документ'))
def _given_cannot_write(ctx, user):
    assert can_write(ctx["owner"], ctx["acl"], user) is False


@when(parsers.parse('владелец выдаёт пользователю "{user}" роль "{role}"'))
def _when_grant(ctx, user, role):
    grant(ctx["acl"], role, user)


@when(parsers.parse('владелец пытается выдать пользователю "{user}" роль "{role}"'))
def _when_grant_bad(ctx, user, role):
    try:
        grant(ctx["acl"], role, user)
    except ValueError as exc:
        ctx["error"] = exc


@then(parsers.parse('пользователь "{user}" может читать документ'))
def _can_read(ctx, user):
    assert can_read(ctx["owner"], ctx["acl"], user) is True


@then(parsers.parse('пользователь "{user}" не может читать документ'))
def _cannot_read(ctx, user):
    assert can_read(ctx["owner"], ctx["acl"], user) is False


@then(parsers.parse('пользователь "{user}" может писать в документ'))
def _can_write(ctx, user):
    assert can_write(ctx["owner"], ctx["acl"], user) is True


@then(parsers.parse('пользователь "{user}" не может писать в документ'))
def _cannot_write(ctx, user):
    assert can_write(ctx["owner"], ctx["acl"], user) is False


@then("возникает ошибка значения")
def _value_error(ctx):
    assert isinstance(ctx["error"], ValueError)


@then(parsers.parse('право чтения у "{user}" равно "{expected}"'))
def _read_matrix(ctx, user, expected):
    assert can_read(ctx["owner"], ctx["acl"], user) is (expected == "да")


@then(parsers.parse('право записи у "{user}" равно "{expected}"'))
def _write_matrix(ctx, user, expected):
    assert can_write(ctx["owner"], ctx["acl"], user) is (expected == "да")
