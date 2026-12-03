import pytest
from app.models.issue import Issue
from app.models.feedback import Feedback
from app.models.notification import Notification
from app.extensions import db

def test_submit_feedback_success(client, sample_users, sample_issue, app):
    # Set issue to Resolved
    with app.app_context():
        issue = Issue.query.get(sample_issue)
        issue.status = 'Resolved'
        db.session.commit()

    # Log in as reporter (Student)
    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    response = client.post(f'/issues/{sample_issue}/feedback', data={
        'rating': '5',
        'comments': 'Technician arrived promptly and resolved the defect quickly.'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"feedback has been recorded" in response.data

    with app.app_context():
        fb = Feedback.query.filter_by(issue_id=sample_issue).first()
        assert fb is not None
        assert fb.rating == 5
        assert fb.user_id == sample_users['student_id']

def test_feedback_rejected_if_issue_not_resolved(client, sample_users, sample_issue, app):
    # Issue status is 'Reported' (not Resolved)
    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    response = client.post(f'/issues/{sample_issue}/feedback', data={
        'rating': '4',
        'comments': 'Premature feedback.'
    }, follow_redirects=True)

    assert b"Feedback can only be submitted after an issue is Resolved or Closed" in response.data

def test_prevent_duplicate_feedback(client, sample_users, sample_issue, app):
    with app.app_context():
        issue = Issue.query.get(sample_issue)
        issue.status = 'Resolved'
        fb = Feedback(
            issue_id=issue.id,
            user_id=sample_users['student_id'],
            rating=4,
            comments='First feedback'
        )
        db.session.add(fb)
        db.session.commit()

    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    response = client.post(f'/issues/{sample_issue}/feedback', data={
        'rating': '5',
        'comments': 'Second duplicate attempt'
    }, follow_redirects=True)

    assert b"already been submitted" in response.data

def test_notifications_api_and_mark_read(client, sample_users, sample_issue, app):
    with app.app_context():
        notif = Notification(
            user_id=sample_users['student_id'],
            issue_id=sample_issue,
            title='Test Notification',
            message='Your issue has been updated.',
            type='status_change',
            is_read=False
        )
        db.session.add(notif)
        db.session.commit()
        notif_id = notif.id

    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    # Fetch notification API
    res = client.get('/api/notifications')
    assert res.status_code == 200
    data = res.get_json()
    assert data['unread_count'] >= 1

    # Mark as read
    res_read = client.post(f'/api/notifications/{notif_id}/read')
    assert res_read.status_code == 200
    assert res_read.get_json()['success'] is True

    with app.app_context():
        notif_updated = Notification.query.get(notif_id)
        assert notif_updated.is_read is True
