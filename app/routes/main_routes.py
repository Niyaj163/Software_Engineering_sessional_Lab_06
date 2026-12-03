from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.repositories.issue_repository import IssueRepository
from app.repositories.feedback_repository import FeedbackRepository

main_bp = Blueprint('main', __name__)
issue_repo = IssueRepository()
feedback_repo = FeedbackRepository()

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('landing.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """
    Role-based dispatcher directing each role to their dedicated SaaS dashboard.
    """
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    elif current_user.is_staff:
        return redirect(url_for('staff.dashboard'))
    else:
        # Student / Teacher dashboard
        user_issues = issue_repo.get_by_reporter(current_user.id)
        # Summaries for the student
        total_reported = len(user_issues)
        in_progress_count = sum(1 for i in user_issues if i.status in ['Assigned', 'In Progress'])
        resolved_count = sum(1 for i in user_issues if i.status in ['Resolved', 'Closed'])
        pending_feedback = [i for i in user_issues if i.status == 'Resolved' and not i.feedback]

        return render_template(
            'dashboard/student.html',
            issues=user_issues,
            total_reported=total_reported,
            in_progress_count=in_progress_count,
            resolved_count=resolved_count,
            pending_feedback=pending_feedback
        )
