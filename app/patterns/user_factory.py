"""
Creational Pattern: Factory Pattern
Implements UserFactory for creating role-specific User instances with encapsulated
validation, role-specific defaults, and secure password hashing.
"""

from typing import Optional
from app.models.user import User

class UserFactory:
    """
    Factory class responsible for instantiating User objects based on requested roles.
    Encapsulates role validation, department requirements, and defaults.
    """

    VALID_ROLES = {'admin', 'staff', 'student_teacher', 'student', 'teacher'}

    @classmethod
    def create_user(
        cls,
        role: str,
        name: str,
        email: str,
        password: str,
        department: Optional[str] = None,
        phone: Optional[str] = None
    ) -> User:
        """
        Creates and returns a User instance with appropriate role configuration.
        """
        if not role or role.lower() not in cls.VALID_ROLES:
            raise ValueError(f"Invalid role '{role}'. Allowed roles: {', '.join(cls.VALID_ROLES)}")

        normalized_role = role.lower()
        if normalized_role in ('student', 'teacher'):
            normalized_role = 'student_teacher'

        if not email or '@' not in email:
            raise ValueError("A valid email address is required.")

        if not name or len(name.strip()) < 2:
            raise ValueError("Name must be at least 2 characters long.")

        if not password or len(password) < 6:
            raise ValueError("Password must be at least 6 characters long.")

        # Create user instance
        user = User(
            name=name.strip(),
            email=email.strip().lower(),
            role=normalized_role,
            department=department.strip() if department else None,
            phone=phone.strip() if phone else None
        )
        user.set_password(password)
        return user

    @classmethod
    def create_admin(cls, name: str, email: str, password: str, department: str = "Campus Administration", phone: str = None) -> User:
        return cls.create_user('admin', name, email, password, department=department, phone=phone)

    @classmethod
    def create_staff(cls, name: str, email: str, password: str, department: str = "Maintenance Department", phone: str = None) -> User:
        return cls.create_user('staff', name, email, password, department=department, phone=phone)

    @classmethod
    def create_student_teacher(cls, name: str, email: str, password: str, department: str = "General", phone: str = None) -> User:
        return cls.create_user('student_teacher', name, email, password, department=department, phone=phone)
