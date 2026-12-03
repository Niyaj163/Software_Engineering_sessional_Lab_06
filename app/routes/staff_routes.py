from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.utils.decorators import staff_required
from app.services.issue_service import IssueService
from app.repositories.issue_repository import IssueRepository

staff_bp = Blueprint('staff', __name__)
issue_service = IssueService()
issue_repo = IssueRepository()

@staff_bp.route('/dashboard')
@login_required
@staff_required
def dashboard():
    all_assigned = issue_repo.get_by_assigned_staff(current_user.id)
    pending_tasks = [i for i in all_assigned if i.status == 'Assigned']
    in_progress_tasks = [i for i in all_assigned if i.status == 'In Progress']
    completed_tasks = [i for i in all_assigned if i.status in ['Resolved', 'Closed']]

    return render_template(
        'dashboard/staff.html',
        pending_tasks=pending_tasks,
        in_progress_tasks=in_progress_tasks,
        completed_tasks=completed_tasks,
        total_tasks=len(all_assigned)
    )

@staff_bp.route('/tasks/<int:issue_id>/update', methods=['POST'])
@login_required
@staff_required
def update_task(issue_id: int):
    new_status = request.form.get('status', '').strip()
    notes = request.form.get('notes', '').strip()

    success, error = issue_service.update_status(
        issue_id=issue_id,
        new_status=new_status,
        actor=current_user,
        notes=notes
    )

    if success:
        flash(f"Task updated to '{new_status}'.", "success")
    else:
        flash(error or "Failed to update task.", "danger")

    return redirect(request.referrer or url_for('staff.dashboard'))
