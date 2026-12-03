from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(30), nullable=False, default='student_teacher')  # admin, student_teacher, staff
    department = db.Column(db.String(100), nullable=True)
    phone = db.Column(db.String(30), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    reported_issues = db.relationship('Issue', backref='reporter', lazy='dynamic', foreign_keys='Issue.reporter_id')
    assigned_tasks = db.relationship('IssueAssignment', backref='staff', lazy='dynamic', foreign_keys='IssueAssignment.staff_id')
    assigned_by_records = db.relationship('IssueAssignment', backref='assigned_by', lazy='dynamic', foreign_keys='IssueAssignment.assigned_by_id')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    feedback_given = db.relationship('Feedback', backref='user', lazy='dynamic')

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == 'admin'

    @property
    def is_staff(self) -> bool:
        return self.role == 'staff'

    @property
    def is_student_teacher(self) -> bool:
        return self.role in ('student_teacher', 'student', 'teacher', 'user')

    @property
    def role_badge_class(self) -> str:
        if self.is_admin:
            return 'bg-purple text-white'
        elif self.is_staff:
            return 'bg-teal text-white'
        return 'bg-secondary text-white'

    @property
    def display_role(self) -> str:
        if self.is_admin:
            return 'Administrator'
        elif self.is_staff:
            return 'Maintenance Staff'
        return 'Student / Teacher'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'department': self.department,
            'phone': self.phone,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<User {self.email} ({self.role})>'
