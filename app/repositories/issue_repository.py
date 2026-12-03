from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy import func
from app.models.issue import Issue
from app.models.assignment import IssueAssignment
from app.repositories.base_repository import BaseRepository
from app.extensions import db

class IssueRepository(BaseRepository[Issue]):
    def __init__(self):
        super().__init__(Issue)

    def get_by_tracking_id(self, tracking_id: str) -> Optional[Issue]:
        return Issue.query.filter_by(tracking_id=tracking_id).first()

    def generate_tracking_id(self) -> str:
        """Generates a sequential human-readable tracking ID like FIX-2026-0001"""
        year = datetime.utcnow().year
        count = Issue.query.count() + 1
        return f"FIX-{year}-{count:04d}"

    def create_issue(
        self,
        title: str,
        description: str,
        category: str,
        building: str,
        location_details: str,
        priority: str,
        reporter_id: int,
        image_path: Optional[str] = None
    ) -> Issue:
        tracking_id = self.generate_tracking_id()
        issue = Issue(
            tracking_id=tracking_id,
            title=title.strip(),
            description=description.strip(),
            category=category,
            building=building.strip(),
            location_details=location_details.strip(),
            priority=priority,
            status='Reported',
            image_path=image_path,
            reporter_id=reporter_id
        )
        return self.add(issue)

    def filter_issues(
        self,
        category: Optional[str] = None,
        priority: Optional[str] = None,
        status: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        search: Optional[str] = None,
        reporter_id: Optional[int] = None,
        staff_id: Optional[int] = None
    ) -> List[Issue]:
        query = Issue.query

        if category and category != 'All':
            query = query.filter(Issue.category == category)
        if priority and priority != 'All':
            query = query.filter(Issue.priority == priority)
        if status and status != 'All':
            query = query.filter(Issue.status == status)

        if reporter_id:
            query = query.filter(Issue.reporter_id == reporter_id)

        if staff_id:
            query = query.join(IssueAssignment, Issue.id == IssueAssignment.issue_id).filter(
                IssueAssignment.staff_id == staff_id,
                IssueAssignment.status == 'Active'
            )

        if search:
            search_term = f"%{search.strip()}%"
            query = query.filter(
                (Issue.title.ilike(search_term)) |
                (Issue.description.ilike(search_term)) |
                (Issue.tracking_id.ilike(search_term)) |
                (Issue.building.ilike(search_term)) |
                (Issue.location_details.ilike(search_term))
            )

        if date_from:
            try:
                dt_from = datetime.strptime(date_from, "%Y-%m-%d")
                query = query.filter(Issue.created_at >= dt_from)
            except ValueError:
                pass

        if date_to:
            try:
                dt_to = datetime.strptime(date_to, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
                query = query.filter(Issue.created_at <= dt_to)
            except ValueError:
                pass

        return query.order_by(Issue.created_at.desc()).all()

    def get_recent_issues(self, limit: int = 5) -> List[Issue]:
        return Issue.query.order_by(Issue.created_at.desc()).limit(limit).all()

    def get_by_reporter(self, reporter_id: int) -> List[Issue]:
        return Issue.query.filter_by(reporter_id=reporter_id).order_by(Issue.created_at.desc()).all()

    def get_by_assigned_staff(self, staff_id: int) -> List[Issue]:
        return Issue.query.join(IssueAssignment, Issue.id == IssueAssignment.issue_id).filter(
            IssueAssignment.staff_id == staff_id,
            IssueAssignment.status == 'Active'
        ).order_by(Issue.updated_at.desc()).all()

    def count_total(self) -> int:
        return Issue.query.count()

    def count_by_status(self) -> Dict[str, int]:
        results = db.session.query(Issue.status, func.count(Issue.id)).group_by(Issue.status).all()
        counts = {status: count for status, count in results}
        # Standardize keys
        standard_statuses = ['Reported', 'Assigned', 'In Progress', 'Resolved', 'Closed', 'Reopened']
        for s in standard_statuses:
            counts.setdefault(s, 0)
        return counts

    def count_by_category(self) -> Dict[str, int]:
        results = db.session.query(Issue.category, func.count(Issue.id)).group_by(Issue.category).all()
        return {cat: count for cat, count in results}

    def count_by_priority(self) -> Dict[str, int]:
        results = db.session.query(Issue.priority, func.count(Issue.id)).group_by(Issue.priority).all()
        counts = {p: count for p, count in results}
        for p in ['Low', 'Medium', 'High', 'Critical']:
            counts.setdefault(p, 0)
        return counts

    def get_monthly_trends(self) -> Dict[str, int]:
        """Returns issue counts aggregated by month (YYYY-MM)"""
        # SQLite strftime format
        results = db.session.query(
            func.strftime('%Y-%m', Issue.created_at).label('month'),
            func.count(Issue.id)
        ).group_by('month').order_by('month').all()

        return {row[0]: row[1] for row in results if row[0]}
