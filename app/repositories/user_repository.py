from typing import Optional, List
from app.models.user import User
from app.repositories.base_repository import BaseRepository
from app.extensions import db

class UserRepository(BaseRepository[User]):
    def __init__(self):
        super().__init__(User)

    def get_by_email(self, email: str) -> Optional[User]:
        if not email:
            return None
        return User.query.filter_by(email=email.strip().lower()).first()

    def get_all_by_role(self, role: str) -> List[User]:
        return User.query.filter_by(role=role).order_by(User.name.asc()).all()

    def get_all_staff(self) -> List[User]:
        return User.query.filter_by(role='staff').order_by(User.name.asc()).all()

    def count_by_role(self, role: str) -> int:
        return User.query.filter_by(role=role).count()

    def count_total(self) -> int:
        return User.query.count()

    def search_users(self, query: str) -> List[User]:
        term = f"%{query.strip()}%"
        return User.query.filter(
            (User.name.ilike(term)) | (User.email.ilike(term)) | (User.department.ilike(term))
        ).all()
