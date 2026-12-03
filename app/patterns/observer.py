"""
Behavioral Pattern: Observer Pattern
Implements an event-driven observer system for Issue lifecycle events.
When an issue is reported, assigned, updated, or resolved, observers are notified
to generate in-app notifications and write to issue audit history.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from app.extensions import db
from app.models.notification import Notification
from app.models.history import IssueHistory

class IssueObserver(ABC):
    """
    Abstract Observer interface.
    """
    @abstractmethod
    def update(self, event_type: str, issue: Any, context: Dict[str, Any]) -> None:
        """
        Handle issue event.
        :param event_type: 'created', 'assigned', 'status_changed', 'reopened', 'feedback_added'
        :param issue: The Issue instance
        :param context: Dictionary containing event metadata (e.g. actor, notes, old_status, new_status, staff)
        """
        pass


class NotificationObserver(IssueObserver):
    """
    Concrete Observer: Generates in-app notifications for relevant stakeholders
    (Reporter, Assigned Staff, or Admins) when issue status or assignment changes.
    """
    def update(self, event_type: str, issue: Any, context: Dict[str, Any]) -> None:
        notifications_to_create = []

        if event_type == 'assigned':
            assigned_staff = context.get('staff')
            assigned_by = context.get('assigned_by')
            notes = context.get('notes', '')

            # Notify the assigned staff member
            if assigned_staff:
                notifications_to_create.append(Notification(
                    user_id=assigned_staff.id,
                    issue_id=issue.id,
                    title=f"New Task Assigned: {issue.tracking_id}",
                    message=f"You have been assigned to issue '{issue.title}' by {assigned_by.name if assigned_by else 'Admin'}. Location: {issue.building} - {issue.location_details}.",
                    type='assignment'
                ))

            # Notify the reporter that someone has been assigned
            if issue.reporter_id:
                staff_name = assigned_staff.name if assigned_staff else "a maintenance technician"
                notifications_to_create.append(Notification(
                    user_id=issue.reporter_id,
                    issue_id=issue.id,
                    title=f"Staff Assigned: {issue.tracking_id}",
                    message=f"Your issue '{issue.title}' has been assigned to {staff_name}.",
                    type='status_change'
                ))

        elif event_type == 'status_changed':
            actor = context.get('actor')
            old_status = context.get('old_status')
            new_status = context.get('new_status')
            notes = context.get('notes', '')

            # Notify the reporter of the status change if the actor isn't the reporter
            if issue.reporter_id and (not actor or actor.id != issue.reporter_id):
                message = f"Your issue '{issue.title}' is now '{new_status}'."
                if notes:
                    message += f" Note: {notes}"
                notifications_to_create.append(Notification(
                    user_id=issue.reporter_id,
                    issue_id=issue.id,
                    title=f"Status Update: {issue.tracking_id} [{new_status}]",
                    message=message,
                    type='status_change'
                ))

            # If resolved, prompt reporter to provide feedback
            if new_status == 'Resolved' and issue.reporter_id:
                notifications_to_create.append(Notification(
                    user_id=issue.reporter_id,
                    issue_id=issue.id,
                    title=f"Please Rate Resolution: {issue.tracking_id}",
                    message=f"Issue '{issue.title}' was marked as Resolved. Please review and submit your feedback rating.",
                    type='feedback'
                ))

        elif event_type == 'reopened':
            actor = context.get('actor')
            notes = context.get('notes', '')
            # Notify assigned staff if any
            if issue.current_assignment and issue.current_assignment.staff_id:
                notifications_to_create.append(Notification(
                    user_id=issue.current_assignment.staff_id,
                    issue_id=issue.id,
                    title=f"Issue Reopened: {issue.tracking_id}",
                    message=f"Issue '{issue.title}' was reopened by {actor.name if actor else 'User'}. Reason: {notes or 'No reason provided'}",
                    type='status_change'
                ))

        # Save notifications
        for notif in notifications_to_create:
            db.session.add(notif)


class AuditLogObserver(IssueObserver):
    """
    Concrete Observer: Automatically maintains a tamper-evident audit history
    of status transitions and actions on issues.
    """
    def update(self, event_type: str, issue: Any, context: Dict[str, Any]) -> None:
        actor = context.get('actor') or context.get('assigned_by')
        actor_id = actor.id if actor else None
        notes = context.get('notes')

        if event_type == 'created':
            history = IssueHistory(
                issue_id=issue.id,
                changed_by_id=actor_id,
                old_status=None,
                new_status='Reported',
                action_type='Issue Created',
                notes=f"Initial submission with priority '{issue.priority}' in category '{issue.category}'."
            )
            db.session.add(history)

        elif event_type == 'assigned':
            staff = context.get('staff')
            staff_name = staff.name if staff else "Unknown"
            history = IssueHistory(
                issue_id=issue.id,
                changed_by_id=actor_id,
                old_status=issue.status,
                new_status='Assigned',
                action_type='Staff Assignment',
                notes=f"Assigned to {staff_name}. Notes: {notes or 'None'}"
            )
            db.session.add(history)

        elif event_type == 'status_changed':
            old_status = context.get('old_status')
            new_status = context.get('new_status')
            history = IssueHistory(
                issue_id=issue.id,
                changed_by_id=actor_id,
                old_status=old_status,
                new_status=new_status,
                action_type='Status Transition',
                notes=notes or f"Status transitioned from {old_status} to {new_status}."
            )
            db.session.add(history)

        elif event_type == 'priority_changed':
            old_priority = context.get('old_priority')
            new_priority = context.get('new_priority')
            history = IssueHistory(
                issue_id=issue.id,
                changed_by_id=actor_id,
                old_status=issue.status,
                new_status=issue.status,
                action_type='Priority Change',
                notes=f"Priority updated from {old_priority} to {new_priority}."
            )
            db.session.add(history)

        elif event_type == 'reopened':
            history = IssueHistory(
                issue_id=issue.id,
                changed_by_id=actor_id,
                old_status=context.get('old_status', 'Resolved'),
                new_status='Reopened',
                action_type='Issue Reopened',
                notes=f"Reopened by user. Feedback/Reason: {notes or 'Dissatisfied with resolution.'}"
            )
            db.session.add(history)


class IssueSubject:
    """
    Subject / Observable in the Observer Pattern.
    Maintains list of observers and dispatches events.
    """
    def __init__(self):
        self._observers: List[IssueObserver] = []

    def attach(self, observer: IssueObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: IssueObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event_type: str, issue: Any, **context) -> None:
        for observer in self._observers:
            observer.update(event_type, issue, context)


# Global issue event dispatcher instance configured with observers
issue_dispatcher = IssueSubject()
issue_dispatcher.attach(NotificationObserver())
issue_dispatcher.attach(AuditLogObserver())
