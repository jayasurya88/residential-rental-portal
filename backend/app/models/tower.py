from datetime import datetime
from app import db

class Tower(db.Model):
    __tablename__ = 'towers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text)
    total_floors = db.Column(db.Integer)
    year_built = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    units = db.relationship('Unit', backref='tower', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert tower object to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'description': self.description,
            'total_floors': self.total_floors,
            'year_built': self.year_built,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'units_count': len(self.units) if self.units else 0
        }
    
    def __repr__(self):
        return f'<Tower {self.name}>'
