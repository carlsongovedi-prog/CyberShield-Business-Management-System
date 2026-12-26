import pytest

from app.core.permissions import has_permission


@pytest.mark.parametrize(
    "role, permission, expected",
    [
        # Owner
        ("Owner", "customers:delete", True),
        ("Owner", "finance:manage", True),
        ("Owner", "employees:manage", True),

        # Admin
        ("Admin", "employees:create", True),
        ("Admin", "employees:invite", True),
        ("Admin", "employees:deactivate", True),
        ("Admin", "roles:assign_manager", True),
        ("Admin", "roles:assign_staff", True),
        ("Admin", "roles:assign_owner", False),

        # Manager
        ("Manager", "customers:create", True),
        ("Manager", "customers:update", True),
        ("Manager", "projects:manage_department", True),
        ("Manager", "tasks:assign_staff", True),
        ("Manager", "employees:create", False),
        ("Manager", "finance:manage", False),

        # Staff
        ("Staff", "customers:read", True),
        ("Staff", "customers:create", True),
        ("Staff", "customers:update", False),
        ("Staff", "projects:read_assigned", True),
        ("Staff", "projects:update_assigned", True),
        ("Staff", "tasks:read_assigned", True),
        ("Staff", "tasks:update_assigned", True),
        ("Staff", "tasks:assign_staff", False),
        ("Staff", "finance:manage", False),

        # Unknown role
        ("Unknown", "customers:read", False),
    ]
)
def test_role_permissions(role, permission, expected):
    assert has_permission(role, permission) is expected
