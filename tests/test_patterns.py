import pytest
from app.patterns.user_factory import UserFactory
from app.patterns.observer import IssueSubject, IssueObserver, NotificationObserver, AuditLogObserver
from app.repositories.user_repository import UserRepository
from app.repositories.issue_repository import IssueRepository
from app.repositories.feedback_repository import FeedbackRepository
from app.models.issue import Issue
from app.models.history import IssueHistory
from app.models.notification import Notification
from app.extensions import db

# ----------------- Factory Pattern Tests -----------------
def test_factory_creates_admin():
    admin = UserFactory.create_admin("Super Admin", "admin@domain.com", "secretpass")
    assert admin.role == 'admin'
    assert admin.is_admin is True
    assert admin.check_password("secretpass") is True
    assert admin.department == "Campus Administration"

def test_factory_creates_staff():
    staff = UserFactory.create_staff("Staff Tech", "staff@domain.com", "secretpass", department="Plumbing")
    assert staff.role == 'staff'
    assert staff.is_staff is True
    assert staff.department == "Plumbing"

def test_factory_creates_student_teacher():
    user = UserFactory.create_student_teacher("Student Joe", "joe@domain.com", "secretpass")
    assert user.role == 'student_teacher'
    assert user.is_student_teacher is True

def test_factory_invalid_role_raises_value_error():
    with pytest.raises(ValueError, match="Invalid role"):
        UserFactory.create_user("superhero", "Hero", "hero@domain.com", "password")

def test_factory_short_password_raises_value_error():
    with pytest.raises(ValueError, match="at least 6 characters"):
        UserFactory.create_admin("Admin", "admin@domain.com", "123")

def test_factory_invalid_email_raises_value_error():
    with pytest.raises(ValueError, match="valid email"):
        UserFactory.create_admin("Admin", "notanemail", "password123")

# ----------------- Repository Pattern Tests -----------------
def test_user_repository_operations(app):
    user_repo = UserRepository()
    user = UserFactory.create_student_teacher("Repo User", "repo@domain.com", "password123")
    user_repo.add(user)

    fetched = user_repo.get_by_email("repo@domain.com")
    assert fetched is not None
    assert fetched.name == "Repo User"

    assert user_repo.count_by_role("student_teacher") >= 1

def test_issue_repository_operations(app, sample_users):
    issue_repo = IssueRepository()
    issue = issue_repo.create_issue(
        title="Fluorescent Light Flicker",
        description="Flickering rapidly causing eye strain in Lab 102.",
        category="Electrical",
        building="Science Quad",
        location_details="Lab 102",
        priority="Low",
        reporter_id=sample_users['student_id']
    )

    assert issue.id is not None
    assert issue.tracking_id.startswith("FIX-")

    filtered = issue_repo.filter_issues(category="Electrical", priority="Low")
    assert len(filtered) >= 1

    status_counts = issue_repo.count_by_status()
    assert 'Reported' in status_counts

# ----------------- Observer Pattern Tests -----------------
class MockObserver(IssueObserver):
    def __init__(self):
        self.events_received = []

    def update(self, event_type, issue, context):
        self.events_received.append((event_type, issue, context))

def test_observer_subscription_and_dispatch(app, sample_users, sample_issue):
    subject = IssueSubject()
    observer = MockObserver()
    subject.attach(observer)

    with app.app_context():
        issue = Issue.query.get(sample_issue)
        subject.notify('status_changed', issue, old_status='Reported', new_status='In Progress')

    assert len(observer.events_received) == 1
    event_type, notified_issue, context = observer.events_received[0]
    assert event_type == 'status_changed'
    assert notified_issue.id == sample_issue
    assert context['new_status'] == 'In Progress'

    # Detach test
    subject.detach(observer)
    subject.notify('status_changed', issue, old_status='In Progress', new_status='Resolved')
    assert len(observer.events_received) == 1  # No new event after detach
