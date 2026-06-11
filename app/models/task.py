"""
Task Model Definition
"""

from datetime import datetime
from app import db


class TaskStatus:
    """Task status constants."""
    PENDING = 'pending'
    IN_PROGRESS = 'in_progress'
    COMPLETED = 'completed'
    CANCELLED = 'cancelled'
    
    CHOICES = [PENDING, IN_PROGRESS, COMPLETED, CANCELLED]


class TaskPriority:
    """Task priority constants."""
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    URGENT = 'urgent'
    
    CHOICES = [LOW, MEDIUM, HIGH, URGENT]


class Task(db.Model):
    """
    Task model representing a todo item.
    """
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(
        db.String(20), 
        nullable=False, 
        default=TaskStatus.PENDING
    )
    priority = db.Column(
        db.String(20), 
        nullable=False, 
        default=TaskPriority.MEDIUM
    )
    due_date = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(
        db.DateTime, 
        nullable=False, 
        default=datetime.utcnow
    )
    updated_at = db.Column(
        db.DateTime, 
        nullable=False, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow
    )
    completed_at = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<Task {self.id}: {self.title}>'
    
    def to_dict(self):
        """Convert task to dictionary representation."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    def to_brief_dict(self):
        """Convert task to brief dictionary (for list views)."""
        return {
            'id': self.id,
            'title': self.title,
            'status': self.status,
            'priority': self.priority,
            'due_date': self.due_date.isoformat() if self.due_date else None
        }
    
    @classmethod
    def validate_status(cls, status):
        """Validate if status is a valid choice."""
        return status in TaskStatus.CHOICES
    
    @classmethod
    def validate_priority(cls, priority):
        """Validate if priority is a valid choice."""
        return priority in TaskPriority.CHOICES