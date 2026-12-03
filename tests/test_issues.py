import pytest
from app.models.issue import Issue
from app.models.assignment import IssueAssignment

def test_create_issue_success(client, sample_users, app):
    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    response = client.post('/issues/new', data={
        'title': 'Leaking Tap in Physics Lab',
        'description': 'Water is constantly running from tap 3 in the general optics darkroom.',
        'category': 'Plumbing',
        'building': 'Science Building',
        'location_details': 'Room 205',
        'priority': 'Medium'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"reported successfully" in response.data

    with app.app_context():
        issue = Issue.query.filter_by(title='Leaking Tap in Physics Lab').first()
        assert issue is not None
        assert issue.category == 'Plumbing'
        assert issue.status == 'Reported'
        assert issue.reporter_id == sample_users['student_id']

def test_create_issue_validation(client, sample_users):
    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    # Short title and missing description
    response = client.post('/issues/new', data={
        'title': 'Bad',
        'description': 'Short',
        'category': 'Plumbing',
        'building': 'Building A',
        'location_details': 'Room 1',
        'priority': 'Medium'
    }, follow_redirects=True)

    assert b"Title must be at least 5 characters" in response.data

def test_admin_assign_issue_to_staff(client, sample_users, sample_issue, app):
    # Log in as admin
    client.post('/auth/login', data={
        'email': sample_users['admin_email'],
        'password': 'adminpassword123'
    })

    response = client.post(f'/admin/issues/{sample_issue}/assign', data={
        'staff_id': sample_users['staff_id'],
        'notes': 'Please inspect ASAP.'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Maintenance staff successfully assigned" in response.data

    with app.app_context():
        issue = Issue.query.get(sample_issue)
        assert issue.status == 'Assigned'
        assert issue.assigned_staff.id == sample_users['staff_id']
        assert issue.current_assignment.notes == 'Please inspect ASAP.'

def test_staff_update_status_workflow(client, sample_users, sample_issue, app):
    # Assign issue first
    with app.app_context():
        issue = Issue.query.get(sample_issue)
        issue.status = 'Assigned'
        assign = IssueAssignment(
            issue_id=issue.id,
            staff_id=sample_users['staff_id'],
            assigned_by_id=sample_users['admin_id'],
            status='Active'
        )
        from app.extensions import db
        db.session.add(assign)
        db.session.commit()

    # Log in as Staff
    client.post('/auth/login', data={
        'email': sample_users['staff_email'],
        'password': 'staffpassword123'
    })

    # Update to In Progress
    res1 = client.post(f'/staff/tasks/{sample_issue}/update', data={
        'status': 'In Progress',
        'notes': 'Diagnosing power cord.'
    }, follow_redirects=True)

    assert res1.status_code == 200
    assert b"Task updated to &#39;In Progress&#39;" in res1.data or b"In Progress" in res1.data

    with app.app_context():
        issue = Issue.query.get(sample_issue)
        assert issue.status == 'In Progress'

    # Update to Resolved
    res2 = client.post(f'/staff/tasks/{sample_issue}/update', data={
        'status': 'Resolved',
        'notes': 'Replaced bulb and reset fuse.'
    }, follow_redirects=True)

    assert res2.status_code == 200

    with app.app_context():
        issue = Issue.query.get(sample_issue)
        assert issue.status == 'Resolved'

def test_student_reopen_resolved_issue(client, sample_users, sample_issue, app):
    # Set issue to Resolved
    with app.app_context():
        from app.extensions import db
        issue = Issue.query.get(sample_issue)
        issue.status = 'Resolved'
        db.session.commit()

    # Log in as reporter (Student)
    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    response = client.post(f'/issues/{sample_issue}/reopen', data={
        'reason': 'Projector still displays distorted colors.'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"reopened" in response.data

    with app.app_context():
        issue = Issue.query.get(sample_issue)
        assert issue.status == 'Reopened'

def test_admin_update_priority(client, sample_users, sample_issue, app):
    client.post('/auth/login', data={
        'email': sample_users['admin_email'],
        'password': 'adminpassword123'
    })

    response = client.post(f'/admin/issues/{sample_issue}/priority', data={
        'priority': 'Critical'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Priority updated to &#39;Critical&#39;" in response.data or b"Critical" in response.data

    with app.app_context():
        issue = Issue.query.get(sample_issue)
        assert issue.priority == 'Critical'

def test_admin_delete_issue(client, sample_users, sample_issue, app):
    client.post('/auth/login', data={
        'email': sample_users['admin_email'],
        'password': 'adminpassword123'
    })

    response = client.post(f'/admin/issues/{sample_issue}/delete', follow_redirects=True)
    assert response.status_code == 200
    assert b"deleted" in response.data

    with app.app_context():
        issue = Issue.query.get(sample_issue)
        assert issue is None
