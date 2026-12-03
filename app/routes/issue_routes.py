import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, send_from_directory, current_app
from flask_login import login_required, current_user
from app.services.issue_service import IssueService
from app.services.feedback_service import FeedbackService
from app.repositories.issue_repository import IssueRepository
from app.repositories.user_repository import UserRepository
from app.utils.helpers import save_uploaded_file

issue_bp = Blueprint('issue', __name__)
issue_service = IssueService()
issue_repo = IssueRepository()
user_repo = UserRepository()
feedback_service = FeedbackService()

@issue_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', '').strip()
        building = request.form.get('building', '').strip()
        location_details = request.form.get('location_details', '').strip()
        priority = request.form.get('priority', 'Medium').strip()

        # Handle optional image upload
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '':
                try:
                    image_path = save_uploaded_file(file)
                except ValueError as err:
                    flash(str(err), "danger")
                    return render_template('issues/create.html', categories=issue_service.VALID_CATEGORIES, priorities=issue_service.VALID_PRIORITIES)

        issue, error = issue_service.create_issue(
            reporter=current_user,
            title=title,
            description=description,
            category=category,
            building=building,
            location_details=location_details,
            priority=priority,
            image_path=image_path
        )

        if issue:
            flash(f"Issue {issue.tracking_id} reported successfully!", "success")
            return redirect(url_for('issue.detail', issue_id=issue.id))
        else:
            flash(error or "Failed to submit issue.", "danger")

    return render_template('issues/create.html', categories=issue_service.VALID_CATEGORIES, priorities=issue_service.VALID_PRIORITIES)

@issue_bp.route('/<int:issue_id>')
@login_required
def detail(issue_id: int):
    issue = issue_repo.get_by_id(issue_id)
    if not issue:
        flash("Issue not found.", "warning")
        return redirect(url_for('main.dashboard'))

    # Access control: Admins can view any issue. Staff can view assigned issues or all campus issues.
    # Students can view their own issues or any campus issue for transparency.
    history_entries = issue.history.all()
    staff_list = user_repo.get_all_staff() if current_user.is_admin else []

    return render_template(
        'issues/detail.html',
        issue=issue,
        history=history_entries,
        staff_list=staff_list,
        valid_statuses=issue_service.VALID_STATUSES
    )

@issue_bp.route('/<int:issue_id>/status', methods=['POST'])
@login_required
def update_status(issue_id: int):
    new_status = request.form.get('status', '').strip()
    notes = request.form.get('notes', '').strip()

    success, error = issue_service.update_status(
        issue_id=issue_id,
        new_status=new_status,
        actor=current_user,
        notes=notes
    )

    if success:
        flash(f"Status updated to '{new_status}'.", "success")
    else:
        flash(error or "Status update failed.", "danger")

    return redirect(url_for('issue.detail', issue_id=issue_id))

@issue_bp.route('/<int:issue_id>/reopen', methods=['POST'])
@login_required
def reopen(issue_id: int):
    reason = request.form.get('reason', '').strip()
    success, error = issue_service.update_status(
        issue_id=issue_id,
        new_status='Reopened',
        actor=current_user,
        notes=reason
    )

    if success:
        flash("Issue has been reopened for further maintenance.", "info")
    else:
        flash(error or "Could not reopen issue.", "danger")

    return redirect(url_for('issue.detail', issue_id=issue_id))

@issue_bp.route('/<int:issue_id>/feedback', methods=['POST'])
@login_required
def submit_feedback(issue_id: int):
    rating = request.form.get('rating')
    comments = request.form.get('comments', '').strip()

    feedback, error = feedback_service.submit_feedback(
        issue_id=issue_id,
        user=current_user,
        rating=rating,
        comments=comments
    )

    if feedback:
        flash("Thank you! Your feedback has been recorded.", "success")
    else:
        flash(error or "Could not record feedback.", "danger")

    return redirect(url_for('issue.detail', issue_id=issue_id))

@issue_bp.route('/uploads/<filename>')
def uploaded_file(filename: str):
    """Securely serve uploaded attachments"""
    upload_folder = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(upload_folder, filename)
