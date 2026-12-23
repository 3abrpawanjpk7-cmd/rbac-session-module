ROLE_PERMISSIONS: dict[str, set[str]] = {
    "admin": {
        "users:read",
        "users:write",
        "users:delete",
        "reports:read",
        "reports:write",
    },
    "editor": {"reports:read", "reports:write"},
    "viewer": {"reports:read"},
}


def has_permission(roles: list[str], required: str) -> bool:
    allowed: set[str] = set()
    for role in roles:
        allowed.update(ROLE_PERMISSIONS.get(role, set()))
    return required in allowed