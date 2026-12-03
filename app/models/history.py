from datetime import datetime
from app.extensions import db

class IssueHistory(db.Model):
    __tablename__ = 'issue_history'

    id = db.Column(db.Integer, primary_key=True)
    issue_id = db.Column(db.Integer, db.ForeignKey('issues.id'), nullable=False)
    changed_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    old_status = db.Column(db.String(30), nullable=True)
    new_status = db.Column(db.String(30), nullable=False)
    action_type = db.Column(db.String(60), nullable=False, default='Status Update')  # Status Update, Assignment, Priority Change, Reopened
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    changed_by = db.relationship('User', foreign_keys=[changed_by_id])

    def __repr__(self):
        return f'<IssueHistory Issue:{self.issue_id} {self.old_status} -> {self.new_status}>'
