ROLE_PERMISSIONS = {
    "Owner": {
        "*"
    },

    "Admin": {
        "customers:read",
        "customers:create",
        "customers:update",

        "employees:create",
        "employees:invite",
        "employees:deactivate",

        "roles:assign_manager",
        "roles:assign_staff",

    },

    "Manager": {
        "customers:read",
        "customers:create",
        "customers:update",

        "projects:read_department",
        "projects:manage_department",

        "tasks:read_department",
        "tasks:manage_department",
        "tasks:assign_staff",

        "reports:operational:read",
        "team:performance:read",
    },

    "Staff": {
        "customers:read",
        "customers:create",

        "projects:read_assigned",
        "projects:update_assigned",

        "tasks:read_assigned",
        "tasks:update_assigned",
    },
}

def has_permission(role: str, permission: str) -> bool:
    """
    Check whether a role has a particular permission.
    """

    permissions = ROLE_PERMISSIONS.get(role, set())

    if "*" in permissions:
        return True

    return permission in permissions
