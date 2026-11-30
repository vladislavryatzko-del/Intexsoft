"""Простая ACL для документа: роли read / write / admin и владелец (owner)."""

# Роли, дающие право чтения / записи. admin включает всё, write включает чтение.
READ_ROLES = ("read", "write", "admin")
WRITE_ROLES = ("write", "admin")
ALL_ROLES = frozenset(READ_ROLES)


def _has_any_role(acl: dict[str, set[str]], roles: tuple[str, ...], user: str) -> bool:
    """True, если user состоит хотя бы в одном из множеств acl[role] (отсутствующий ключ = пусто)."""
    return any(user in acl.get(role, ()) for role in roles)


def can_read(owner: str, acl: dict[str, set[str]], user: str) -> bool:
    """Читать может owner или user из acl['read'] / acl['write'] / acl['admin']."""
    return user == owner or _has_any_role(acl, READ_ROLES, user)


def can_write(owner: str, acl: dict[str, set[str]], user: str) -> bool:
    """Писать: owner, write или admin."""
    return user == owner or _has_any_role(acl, WRITE_ROLES, user)


def grant(acl: dict[str, set[str]], role: str, user: str) -> None:
    """role in {'read','write','admin'}; иначе ValueError."""
    if role not in ALL_ROLES:
        raise ValueError(f"unknown role: {role!r}; expected one of {sorted(ALL_ROLES)}")
    acl.setdefault(role, set()).add(user)
