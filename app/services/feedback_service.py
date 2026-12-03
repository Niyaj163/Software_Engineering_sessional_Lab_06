from typing import Optional, Tuple
from app.models.feedback import Feedback
from app.models.user import User
from app.repositories.feedback_repository import FeedbackRepository
from app.repositories.issue_repository import IssueRepository
from app.extensions import db

class FeedbackService:
    def __init__(self, feedback_repo: Optional[FeedbackRepository] = None, issue_repo: Optional[IssueRepository] = None):
        self.feedback_repo = feedback_repo or FeedbackRepository()
        self.issue_repo = issue_repo or IssueRepository()

    def submit_feedback(
        self,
        issue_id: int,
        user: User,
        rating: int,
        comments: Optional[str] = None
    ) -> Tuple[Optional[Feedback], Optional[str]]:
        issue = self.issue_repo.get_by_id(issue_id)
        if not issue:
            return None, "Issue not found."

        if issue.reporter_id != user.id and not user.is_admin:
            return None, "Only the reporter of the issue can provide resolution feedback."

        if issue.status not in ['Resolved', 'Closed']:
            return None, "Feedback can only be submitted after an issue is Resolved or Closed."

        # Check existing feedback
        existing = self.feedback_repo.get_by_issue_id(issue_id)
        if existing:
            return None, "Feedback has already been submitted for this issue."

        try:
            rating_val = int(rating)
            if rating_val < 1 or rating_val > 5:
                return None, "Rating must be an integer between 1 and 5 stars."
        except (ValueError, TypeError):
            return None, "Invalid rating value."

        try:
            feedback = Feedback(
                issue_id=issue.id,
                user_id=user.id,
                rating=rating_val,
                comments=comments.strip() if comments else None
            )
            saved = self.feedback_repo.add(feedback)
            return saved, None
        except Exception as e:
            db.session.rollback()
            return None, f"Error saving feedback: {str(e)}"
