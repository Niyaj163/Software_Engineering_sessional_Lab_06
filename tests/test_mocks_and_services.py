from unittest.mock import MagicMock, patch
import pytest
from app.services.issue_service import IssueService
from app.services.analytics_service import AnalyticsService
from app.models.user import User
from app.models.issue import Issue

@patch('app.services.issue_service.issue_dispatcher')
@patch('app.services.issue_service.db')
def test_issue_service_with_mocked_repositories(mock_db, mock_dispatcher):
    """
    Demonstrates unit testing the IssueService in total isolation
    using mock objects for external repository and database dependencies.
    """
    mock_issue_repo = MagicMock()
    mock_user_repo = MagicMock()

    service = IssueService(issue_repo=mock_issue_repo, user_repo=mock_user_repo)

    reporter = User(id=1, name="Test User", email="user@domain.com", role="student_teacher")

    mock_issue = Issue(
        id=99,
        tracking_id="FIX-2026-9999",
        title="Mock Broken Pipe",
        description="Detailed mock description",
        category="Plumbing",
        building="Hall A",
        location_details="Room 10",
        priority="High",
        status="Reported",
        reporter_id=reporter.id
    )
    mock_issue_repo.create_issue.return_value = mock_issue

    # Execute service method
    created_issue, error = service.create_issue(
        reporter=reporter,
        title="Mock Broken Pipe",
        description="Detailed mock description",
        category="Plumbing",
        building="Hall A",
        location_details="Room 10",
        priority="High"
    )

    assert error is None
    assert created_issue.id == 99
    assert mock_issue_repo.create_issue.called is True
    assert mock_dispatcher.notify.called is True
    assert mock_db.session.commit.called is True

def test_issue_service_validation_short_description():
    mock_issue_repo = MagicMock()
    service = IssueService(issue_repo=mock_issue_repo)
    reporter = User(id=1, name="Test", role="student_teacher")

    issue, error = service.create_issue(
        reporter=reporter,
        title="Valid Title Here",
        description="Too short",
        category="Plumbing",
        building="Hall A",
        location_details="Room 1"
    )

    assert issue is None
    assert "Description must be at least 10 characters" in error
    assert mock_issue_repo.create_issue.called is False

def test_analytics_service_calculation():
    """
    Tests AnalyticsService calculations using mocked repositories.
    """
    mock_issue_repo = MagicMock()
    mock_user_repo = MagicMock()
    mock_feedback_repo = MagicMock()

    mock_issue_repo.count_by_status.return_value = {
        'Reported': 4,
        'Assigned': 2,
        'In Progress': 3,
        'Resolved': 5,
        'Closed': 5,
        'Reopened': 1
    }
    mock_issue_repo.count_by_category.return_value = {'Electrical': 10, 'Plumbing': 10}
    mock_issue_repo.count_by_priority.return_value = {'Low': 5, 'Medium': 10, 'High': 4, 'Critical': 1}
    mock_issue_repo.get_monthly_trends.return_value = {'2026-11': 20}
    mock_issue_repo.count_total.return_value = 20
    mock_user_repo.count_by_role.return_value = 4
    mock_user_repo.count_total.return_value = 50
    mock_feedback_repo.get_average_rating.return_value = 4.8

    analytics = AnalyticsService(
        issue_repo=mock_issue_repo,
        user_repo=mock_user_repo,
        feedback_repo=mock_feedback_repo
    )

    metrics = analytics.get_admin_metrics()

    assert metrics['total_issues'] == 20
    assert metrics['pending_issues'] == 5  # Reported (4) + Reopened (1)
    assert metrics['assigned_issues'] == 2
    assert metrics['in_progress_issues'] == 3
    assert metrics['resolved_issues'] == 5
    assert metrics['closed_issues'] == 5
    assert metrics['resolution_rate'] == 50.0  # (5 + 5) / 20 * 100
    assert metrics['avg_rating'] == 4.8
    assert metrics['staff_count'] == 4
