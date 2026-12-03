import pytest
import os
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.issue import Issue
from app.patterns.user_factory import UserFactory

@pytest.fixture
def app():
    os.environ['FLASK_CONFIG'] = 'testing'
    app = create_app('testing')

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()

@pytest.fixture
def sample_users(app):
    """Seed test users for each role using UserFactory"""
    with app.app_context():
        admin = UserFactory.create_admin(
            name="Test Admin",
            email="admin_test@fixtrack.edu",
            password="adminpassword123",
            department="Admin Office"
        )
        staff = UserFactory.create_staff(
            name="Test Staff",
            email="staff_test@fixtrack.edu",
            password="staffpassword123",
            department="Electrical Maintenance"
        )
        student = UserFactory.create_student_teacher(
            name="Test Student",
            email="student_test@fixtrack.edu",
            password="studentpassword123",
            department="CSE"
        )
        db.session.add_all([admin, staff, student])
        db.session.commit()

        # Re-fetch ids
        return {
            'admin_id': admin.id,
            'staff_id': staff.id,
            'student_id': student.id,
            'admin_email': admin.email,
            'staff_email': staff.email,
            'student_email': student.email
        }

@pytest.fixture
def sample_issue(app, sample_users):
    with app.app_context():
        issue = Issue(
            tracking_id="FIX-TEST-0001",
            title="Broken Projector in Test Hall",
            description="Projector lamp will not power on during test.",
            category="Classroom",
            building="Academic 1",
            location_details="Room 101",
            priority="High",
            status="Reported",
            reporter_id=sample_users['student_id']
        )
        db.session.add(issue)
        db.session.commit()
        return issue.id
