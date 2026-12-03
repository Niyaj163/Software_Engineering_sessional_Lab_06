import pytest
from app.models.user import User

def test_user_registration_success(client, app):
    response = client.post('/auth/register', data={
        'name': 'New Student User',
        'email': 'newstudent@fixtrack.edu',
        'password': 'password123',
        'confirm_password': 'password123',
        'role': 'student_teacher',
        'department': 'CSE',
        'phone': '+8801700112233'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Registration successful" in response.data

    with app.app_context():
        user = User.query.filter_by(email='newstudent@fixtrack.edu').first()
        assert user is not None
        assert user.name == 'New Student User'
        assert user.role == 'student_teacher'
        assert user.check_password('password123') is True

def test_user_registration_duplicate_email(client, sample_users):
    response = client.post('/auth/register', data={
        'name': 'Duplicate User',
        'email': sample_users['student_email'],
        'password': 'password123',
        'confirm_password': 'password123',
        'role': 'student_teacher'
    }, follow_redirects=True)

    assert b"already exists" in response.data

def test_user_registration_mismatched_password(client):
    response = client.post('/auth/register', data={
        'name': 'Mismatch User',
        'email': 'mismatch@fixtrack.edu',
        'password': 'password123',
        'confirm_password': 'differentpassword',
        'role': 'student_teacher'
    }, follow_redirects=True)

    assert b"Passwords do not match" in response.data

def test_login_successful(client, sample_users):
    response = client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Welcome back" in response.data
    assert b"Dashboard" in response.data

def test_login_invalid_credentials(client, sample_users):
    response = client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'wrongpassword'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Invalid email or password" in response.data

def test_logout(client, sample_users):
    # Log in first
    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    # Log out
    response = client.get('/auth/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b"signed out safely" in response.data

def test_admin_route_forbidden_for_student(client, sample_users):
    # Log in as Student
    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    # Attempt to access Admin dashboard
    response = client.get('/admin/dashboard')
    assert response.status_code == 403

def test_staff_route_forbidden_for_student(client, sample_users):
    # Log in as Student
    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    # Attempt to access Staff workstation
    response = client.get('/staff/dashboard')
    assert response.status_code == 403

def test_admin_can_access_admin_dashboard(client, sample_users):
    # Log in as Admin
    client.post('/auth/login', data={
        'email': sample_users['admin_email'],
        'password': 'adminpassword123'
    })

    response = client.get('/admin/dashboard')
    assert response.status_code == 200
    assert b"Campus Operations Dashboard" in response.data
