from datetime import datetime
from app.extensions import db

class IssueAssignment(db.Model):
    __tablename__ = 'issue_assignments'

    id = db.Column(db.Integer, primary_key=True)
    issue_id = db.Column(db.Integer, db.ForeignKey('issues.id'), nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(30), default='Active')  # Active, Completed, Reassigned
    notes = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<IssueAssignment Issue:{self.issue_id} Staff:{self.staff_id} Status:{self.status}>'
