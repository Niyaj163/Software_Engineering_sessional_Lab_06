from typing import Optional, List, Tuple
from app.models.issue import Issue
from app.models.assignment import IssueAssignment
from app.models.user import User
from app.repositories.issue_repository import IssueRepository
from app.repositories.user_repository import UserRepository
from app.patterns.observer import issue_dispatcher
from app.extensions import db

class IssueService:
    def __init__(self, issue_repo: Optional[IssueRepository] = None, user_repo: Optional[UserRepository] = None):
        self.issue_repo = issue_repo or IssueRepository()
        self.user_repo = user_repo or UserRepository()

    VALID_CATEGORIES = [
        'Electrical',
        'Plumbing',
        'Internet',
        'Computer/Lab Equipment',
        'Furniture',
        'Classroom',
        'Other'
    ]

    VALID_PRIORITIES = ['Low', 'Medium', 'High', 'Critical']
    VALID_STATUSES = ['Reported', 'Assigned', 'In Progress', 'Resolved', 'Closed', 'Reopened']

    def create_issue(
        self,
        reporter: User,
        title: str,
        description: str,
        category: str,
        building: str,
        location_details: str,
        priority: str = 'Medium',
        image_path: Optional[str] = None
    ) -> Tuple[Optional[Issue], Optional[str]]:
        if not title or len(title.strip()) < 5:
            return None, "Title must be at least 5 characters long."
        if not description or len(description.strip()) < 10:
            return None, "Description must be at least 10 characters long."
        if category not in self.VALID_CATEGORIES:
            return None, f"Invalid category. Allowed: {', '.join(self.VALID_CATEGORIES)}"
        if priority not in self.VALID_PRIORITIES:
            priority = 'Medium'
        if not building or not location_details:
            return None, "Building and location details are required."

        try:
            issue = self.issue_repo.create_issue(
                title=title,
                description=description,
                category=category,
                building=building,
                location_details=location_details,
                priority=priority,
                reporter_id=reporter.id,
                image_path=image_path
            )

            # Observer Pattern: notify observers of new issue creation
            issue_dispatcher.notify('created', issue, actor=reporter)
            db.session.commit()
            return issue, None
        except Exception as e:
            db.session.rollback()
            return None, f"Failed to report issue: {str(e)}"

    def assign_staff(
        self,
        issue_id: int,
        staff_id: int,
        assigned_by: User,
        notes: Optional[str] = None
    ) -> Tuple[bool, Optional[str]]:
        issue = self.issue_repo.get_by_id(issue_id)
        if not issue:
            return False, "Issue not found."

        staff = self.user_repo.get_by_id(staff_id)
        if not staff or not staff.is_staff:
            return False, "Invalid maintenance staff member selected."

        try:
            # Mark existing active assignments as Reassigned
            for assignment in issue.assignments.filter_by(status='Active').all():
                assignment.status = 'Reassigned'

            new_assignment = IssueAssignment(
                issue_id=issue.id,
                staff_id=staff.id,
                assigned_by_id=assigned_by.id,
                status='Active',
                notes=notes.strip() if notes else None
            )
            db.session.add(new_assignment)

            old_status = issue.status
            issue.status = 'Assigned'

            # Observer Pattern: notify staff and reporter
            issue_dispatcher.notify('assigned', issue, staff=staff, assigned_by=assigned_by, notes=notes)
            db.session.commit()
            return True, None
        except Exception as e:
            db.session.rollback()
            return False, f"Error assigning staff: {str(e)}"

    def update_status(
        self,
        issue_id: int,
        new_status: str,
        actor: User,
        notes: Optional[str] = None
    ) -> Tuple[bool, Optional[str]]:
        issue = self.issue_repo.get_by_id(issue_id)
        if not issue:
            return False, "Issue not found."

        if new_status not in self.VALID_STATUSES:
            return False, f"Invalid status '{new_status}'."

        old_status = issue.status
        if old_status == new_status:
            return True, None  # No change

        # Authorization checks:
        # Reporter can reopen if Resolved or Closed
        # Staff can update In Progress or Resolved
        # Admin can transition any status
        if actor.is_admin:
            pass
        elif actor.is_staff:
            current_assign = issue.current_assignment
            if not current_assign or current_assign.staff_id != actor.id:
                return False, "You can only update status for tasks assigned to you."
            if new_status not in ['In Progress', 'Resolved']:
                return False, "Staff can only set status to 'In Progress' or 'Resolved'."
        elif actor.id == issue.reporter_id:
            if new_status == 'Reopened':
                if old_status not in ['Resolved', 'Closed']:
                    return False, "You can only reopen issues that have been Resolved or Closed."
            elif new_status == 'Closed':
                if old_status != 'Resolved':
                    return False, "You can only close an issue once it is Resolved."
            else:
                return False, "Unauthorized status change requested."
        else:
            return False, "Permission denied."

        try:
            issue.status = new_status
            event = 'reopened' if new_status == 'Reopened' else 'status_changed'
            issue_dispatcher.notify(
                event,
                issue,
                actor=actor,
                old_status=old_status,
                new_status=new_status,
                notes=notes
            )
            db.session.commit()
            return True, None
        except Exception as e:
            db.session.rollback()
            return False, f"Status update failed: {str(e)}"

    def update_priority(
        self,
        issue_id: int,
        new_priority: str,
        actor: User
    ) -> Tuple[bool, Optional[str]]:
        if not actor.is_admin:
            return False, "Only administrators can modify priority."

        issue = self.issue_repo.get_by_id(issue_id)
        if not issue:
            return False, "Issue not found."

        if new_priority not in self.VALID_PRIORITIES:
            return False, f"Invalid priority '{new_priority}'."

        old_priority = issue.priority
        if old_priority == new_priority:
            return True, None

        try:
            issue.priority = new_priority
            issue_dispatcher.notify(
                'priority_changed',
                issue,
                actor=actor,
                old_priority=old_priority,
                new_priority=new_priority
            )
            db.session.commit()
            return True, None
        except Exception as e:
            db.session.rollback()
            return False, str(e)

    def delete_issue(self, issue_id: int, actor: User) -> Tuple[bool, Optional[str]]:
        if not actor.is_admin:
            return False, "Only administrators can delete issues."

        issue = self.issue_repo.get_by_id(issue_id)
        if not issue:
            return False, "Issue not found."

        try:
            self.issue_repo.delete(issue)
            return True, None
        except Exception as e:
            db.session.rollback()
            return False, f"Delete failed: {str(e)}"
