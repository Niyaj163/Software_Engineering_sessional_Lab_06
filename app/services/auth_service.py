from typing import Optional, Tuple
from app.models.user import User
from app.patterns.user_factory import UserFactory
from app.repositories.user_repository import UserRepository

class AuthService:
    def __init__(self, user_repo: Optional[UserRepository] = None):
        self.user_repo = user_repo or UserRepository()

    def register_user(
        self,
        name: str,
        email: str,
        password: str,
        role: str = 'student_teacher',
        department: Optional[str] = None,
        phone: Optional[str] = None
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        Registers a new user through UserFactory and persists via UserRepository.
        Returns (user, error_message).
        """
        existing_user = self.user_repo.get_by_email(email)
        if existing_user:
            return None, "An account with this email already exists."

        try:
            # Creational Pattern: UserFactory constructs the user
            user = UserFactory.create_user(
                role=role,
                name=name,
                email=email,
                password=password,
                department=department,
                phone=phone
            )
            created_user = self.user_repo.add(user)
            return created_user, None
        except ValueError as err:
            return None, str(err)
        except Exception as e:
            self.user_repo.rollback()
            return None, f"An unexpected error occurred: {str(e)}"

    def authenticate_user(self, email: str, password: str) -> Tuple[Optional[User], Optional[str]]:
        """
        Validates credentials and returns (User, error_message).
        """
        if not email or not password:
            return None, "Email and password are required."

        user = self.user_repo.get_by_email(email)
        if not user or not user.check_password(password):
            return None, "Invalid email or password."

        return user, None

    def update_profile(
        self,
        user: User,
        name: str,
        department: Optional[str] = None,
        phone: Optional[str] = None,
        new_password: Optional[str] = None
    ) -> Tuple[bool, Optional[str]]:
        try:
            if name and len(name.strip()) >= 2:
                user.name = name.strip()
            if department is not None:
                user.department = department.strip()
            if phone is not None:
                user.phone = phone.strip()

            if new_password:
                if len(new_password) < 6:
                    return False, "New password must be at least 6 characters."
                user.set_password(new_password)

            self.user_repo.commit()
            return True, None
        except Exception as e:
            self.user_repo.rollback()
            return False, str(e)
