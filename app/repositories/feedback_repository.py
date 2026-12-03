from typing import Optional, List
from sqlalchemy import func
from app.models.feedback import Feedback
from app.repositories.base_repository import BaseRepository
from app.extensions import db

class FeedbackRepository(BaseRepository[Feedback]):
    def __init__(self):
        super().__init__(Feedback)

    def get_by_issue_id(self, issue_id: int) -> Optional[Feedback]:
        return Feedback.query.filter_by(issue_id=issue_id).first()

    def get_for_user(self, user_id: int) -> List[Feedback]:
        return Feedback.query.filter_by(user_id=user_id).order_by(Feedback.created_at.desc()).all()

    def get_average_rating(self) -> float:
        avg = db.session.query(func.avg(Feedback.rating)).scalar()
        return round(float(avg), 2) if avg else 0.0

    def get_ratings_breakdown(self):
        results = db.session.query(Feedback.rating, func.count(Feedback.id)).group_by(Feedback.rating).all()
        counts = {r: count for r, count in results}
        for i in range(1, 6):
            counts.setdefault(i, 0)
        return counts
