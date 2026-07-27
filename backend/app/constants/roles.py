"""
User role constants.
"""

from enum import Enum


class Role(str, Enum):
    """User roles."""
    
    RESEARCHER = "researcher"
    CONSERVATION_OFFICER = "conservation_officer"
    FOREST_OFFICER = "forest_officer"
    ADMIN = "admin"


# Role hierarchy (higher number = more permissions)
ROLE_HIERARCHY = {
    Role.RESEARCHER: 1,
    Role.CONSERVATION_OFFICER: 2,
    Role.FOREST_OFFICER: 2,
    Role.ADMIN: 3,
}
