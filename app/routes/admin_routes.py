from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.utils.decorators import admin_required
from app.services.analytics_service import AnalyticsService
from app.services.issue_service import IssueService
from app.repositories.issue_repository import IssueRepository
from app.repositories.user_repository import UserRepository

admin_bp = Blueprint('admin', __name__)
analytics_service = AnalyticsService()
issue_service = IssueService()
issue_repo = IssueRepository()
user_repo = UserRepository()

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    metrics = analytics_service.get_admin_metrics()
    recent_issues = issue_repo.get_recent_issues(limit=6)
    staff_members = user_repo.get_all_staff()

    return render_template(
        'dashboard/admin.html',
        metrics=metrics,
        recent_issues=recent_issues,
        staff_members=staff_members
    )

@admin_bp.route('/issues')
@login_required
@admin_required
def issues_list():
    category = request.args.get('category', 'All')
    priority = request.args.get('priority', 'All')
    status = request.args.get('status', 'All')
    search = request.args.get('search', '').strip()
    date_from = request.args.get('date_from', '').strip()
    date_to = request.args.get('date_to', '').strip()

    issues = issue_repo.filter_issues(
        category=category,
        priority=priority,
        status=status,
        search=search,
        date_from=date_from or None,
        date_to=date_to or None
    )

    staff_members = user_repo.get_all_staff()

    return render_template(
        'admin/issues.html',
        issues=issues,
        staff_members=staff_members,
        selected_category=category,
        selected_priority=priority,
        selected_status=status,
        search=search,
        date_from=date_from,
        date_to=date_to,
        categories=issue_service.VALID_CATEGORIES,
        priorities=issue_service.VALID_PRIORITIES,
        statuses=issue_service.VALID_STATUSES
    )

@admin_bp.route('/issues/<int:issue_id>/assign', methods=['POST'])
@login_required
@admin_required
def assign_staff(issue_id: int):
    staff_id = request.form.get('staff_id', type=int)
    notes = request.form.get('notes', '').strip()

    success, error = issue_service.assign_staff(
        issue_id=issue_id,
        staff_id=staff_id,
        assigned_by=current_user,
        notes=notes
    )

    if success:
        flash("Maintenance staff successfully assigned.", "success")
    else:
        flash(error or "Assignment failed.", "danger")

    return redirect(request.referrer or url_for('admin.issues_list'))

@admin_bp.route('/issues/<int:issue_id>/priority', methods=['POST'])
@login_required
@admin_required
def change_priority(issue_id: int):
    new_priority = request.form.get('priority', '').strip()
    success, error = issue_service.update_priority(issue_id, new_priority, current_user)

    if success:
        flash(f"Priority updated to '{new_priority}'.", "success")
    else:
        flash(error or "Priority update failed.", "danger")

    return redirect(request.referrer or url_for('admin.issues_list'))

@admin_bp.route('/issues/<int:issue_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_issue(issue_id: int):
    success, error = issue_service.delete_issue(issue_id, current_user)

    if success:
        flash("Issue report has been deleted.", "info")
    else:
        flash(error or "Could not delete issue.", "danger")

    return redirect(url_for('admin.issues_list'))

@admin_bp.route('/staff')
@login_required
@admin_required
def staff_list():
    staff_members = user_repo.get_all_staff()
    # Compute active workload for each staff member
    staff_workload = []
    for staff in staff_members:
        assigned = issue_repo.get_by_assigned_staff(staff.id)
        active_tasks = [t for t in assigned if t.status in ['Assigned', 'In Progress']]
        resolved_tasks = [t for t in assigned if t.status in ['Resolved', 'Closed']]
        staff_workload.append({
            'staff': staff,
            'active_count': len(active_tasks),
            'resolved_count': len(resolved_tasks),
            'tasks': active_tasks
        })

    return render_template('admin/staff.html', staff_workload=staff_workload)
