"""
Task model for the application.
"""
from datetime import datetime
from app.extensions import db


class Task(db.Model):
    """Task model representing a todo item."""
    
    __tablename__ = "tasks"
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    completed = db.Column(db.Boolean, default=False, nullable=False, index=True)
    priority = db.Column(db.Integer, default=0, nullable=False, index=True)
    due_date = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow, 
        nullable=False
    )
    
    def __repr__(self):
        return f"<Task {self.id}: {self.title[:50]}>"
    
    def to_dict(self):
        """Convert task to dictionary representation."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "priority": self.priority,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
    
    def to_brief_dict(self):
        """Convert task to brief dictionary representation (for lists)."""
        return {
            "id": self.id,
            "title": self.title,
            "completed": self.completed,
            "priority": self.priority,
            "due_date": self.due_date.isoformat() if self.due_date else None,
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create a Task instance from a dictionary."""
        return cls(
            title=data.get("title"),
            description=data.get("description"),
            completed=data.get("completed", False),
            priority=data.get("priority", 0),
            due_date=data.get("due_date"),
        )
    
    def update_from_dict(self, data):
        """Update task fields from a dictionary."""
        if "title" in data:
            self.title = data["title"]
        if "description" in data:
            self.description = data["description"]
        if "completed" in data:
            self.completed = data["completed"]
        if "priority" in data:
            self.priority = data["priority"]
        if "due_date" in data:
            self.due_date = data["due_date"]
        self.updated_at = datetime.utcnow()