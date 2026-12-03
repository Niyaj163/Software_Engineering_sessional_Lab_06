from datetime import datetime
from app.extensions import db

class Issue(db.Model):
    __tablename__ = 'issues'

    id = db.Column(db.Integer, primary_key=True)
    tracking_id = db.Column(db.String(30), unique=True, nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(60), nullable=False)  # Electrical, Plumbing, Internet, etc.
    building = db.Column(db.String(100), nullable=False)
    location_details = db.Column(db.String(150), nullable=False)
    priority = db.Column(db.String(20), nullable=False, default='Medium')  # Low, Medium, High, Critical
    status = db.Column(db.String(30), nullable=False, default='Reported')  # Reported, Assigned, In Progress, Resolved, Closed, Reopened
    image_path = db.Column(db.String(255), nullable=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    assignments = db.relationship('IssueAssignment', backref='issue', lazy='dynamic', cascade='all, delete-orphan')
    history = db.relationship('IssueHistory', backref='issue', lazy='dynamic', cascade='all, delete-orphan', order_by='IssueHistory.created_at.desc()')
    feedback = db.relationship('Feedback', backref='issue', uselist=False, cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='issue', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def current_assignment(self):
        """Returns the most recent active assignment, if any."""
        return self.assignments.filter_by(status='Active').order_by(db.desc('assigned_at')).first()

    @property
    def assigned_staff(self):
        assignment = self.current_assignment
        return assignment.staff if assignment else None

    @property
    def priority_badge_class(self):
        badges = {
            'Low': 'bg-info text-white',
            'Medium': 'bg-primary text-white',
            'High': 'bg-warning text-dark',
            'Critical': 'bg-danger text-white'
        }
        return badges.get(self.priority, 'bg-secondary text-white')

    @property
    def status_badge_class(self):
        badges = {
            'Reported': 'bg-secondary text-white',
            'Assigned': 'bg-info text-white',
            'In Progress': 'bg-warning text-dark',
            'Resolved': 'bg-success text-white',
            'Closed': 'bg-dark text-white',
            'Reopened': 'bg-danger text-white'
        }
        return badges.get(self.status, 'bg-light text-dark')

    def to_dict(self):
        return {
            'id': self.id,
            'tracking_id': self.tracking_id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'building': self.building,
            'location_details': self.location_details,
            'priority': self.priority,
            'status': self.status,
            'image_path': self.image_path,
            'reporter': self.reporter.name if self.reporter else None,
            'reporter_id': self.reporter_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'assigned_staff': self.assigned_staff.name if self.assigned_staff else None
        }

    def __repr__(self):
        return f'<Issue {self.tracking_id}: {self.title} [{self.status}]>'
