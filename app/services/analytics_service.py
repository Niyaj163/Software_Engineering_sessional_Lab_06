from typing import Dict, Any
from app.repositories.issue_repository import IssueRepository
from app.repositories.user_repository import UserRepository
from app.repositories.feedback_repository import FeedbackRepository

class AnalyticsService:
    def __init__(
        self,
        issue_repo: IssueRepository = None,
        user_repo: UserRepository = None,
        feedback_repo: FeedbackRepository = None
    ):
        self.issue_repo = issue_repo or IssueRepository()
        self.user_repo = user_repo or UserRepository()
        self.feedback_repo = feedback_repo or FeedbackRepository()

    def get_admin_metrics(self) -> Dict[str, Any]:
        """
        Calculates KPIs and datasets for Chart.js rendering on Admin Dashboard:
        - Total reported issues
        - Pending issues (Reported / Reopened)
        - Assigned issues
        - In-progress issues
        - Resolved issues
        - Closed issues
        - Maintenance staff count
        - Average user satisfaction rating
        - Category breakdown
        - Priority breakdown
        - Monthly trend
        """
        status_counts = self.issue_repo.count_by_status()
        category_counts = self.issue_repo.count_by_category()
        priority_counts = self.issue_repo.count_by_priority()
        monthly_trends = self.issue_repo.get_monthly_trends()
        staff_count = self.user_repo.count_by_role('staff')
        total_users = self.user_repo.count_total()
        avg_rating = self.feedback_repo.get_average_rating()
        total_issues = self.issue_repo.count_total()

        pending_count = status_counts.get('Reported', 0) + status_counts.get('Reopened', 0)
        assigned_count = status_counts.get('Assigned', 0)
        in_progress_count = status_counts.get('In Progress', 0)
        resolved_count = status_counts.get('Resolved', 0)
        closed_count = status_counts.get('Closed', 0)

        # Resolution rate percentage
        resolved_or_closed = resolved_count + closed_count
        resolution_rate = round((resolved_or_closed / total_issues * 100), 1) if total_issues > 0 else 0.0

        return {
            'total_issues': total_issues,
            'pending_issues': pending_count,
            'assigned_issues': assigned_count,
            'in_progress_issues': in_progress_count,
            'resolved_issues': resolved_count,
            'closed_issues': closed_count,
            'staff_count': staff_count,
            'total_users': total_users,
            'avg_rating': avg_rating,
            'resolution_rate': resolution_rate,
            'status_counts': status_counts,
            'category_counts': category_counts,
            'priority_counts': priority_counts,
            'monthly_trends': monthly_trends
        }
