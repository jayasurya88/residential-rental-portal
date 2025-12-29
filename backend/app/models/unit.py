from datetime import datetime
from app import db

class Unit(db.Model):
    __tablename__ = 'units'
    
    id = db.Column(db.Integer, primary_key=True)
    tower_id = db.Column(db.Integer, db.ForeignKey('towers.id'), nullable=False)
    unit_number = db.Column(db.String(20), nullable=False)
    floor_number = db.Column(db.Integer, nullable=False)
    bedroom_count = db.Column(db.Integer, nullable=False)
    bathroom_count = db.Column(db.Integer, nullable=False)
    area_sqft = db.Column(db.Integer, nullable=False)
    rent_amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), default='available', nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    bookings = db.relationship('Booking', backref='unit', lazy=True, cascade='all, delete-orphan')
    leases = db.relationship('Lease', backref='unit', lazy=True, cascade='all, delete-orphan')
    amenities = db.relationship('UnitAmenity', backref='unit', lazy=True, cascade='all, delete-orphan')
    
    __table_args__ = (db.UniqueConstraint('tower_id', 'unit_number'),)
    
    def to_dict(self, include_amenities=False):
        """Convert unit object to dictionary"""
        result = {
            'id': self.id,
            'tower_id': self.tower_id,
            'tower_name': self.tower.name if self.tower else None,
            'unit_number': self.unit_number,
            'floor_number': self.floor_number,
            'bedroom_count': self.bedroom_count,
            'bathroom_count': self.bathroom_count,
            'area_sqft': self.area_sqft,
            'rent_amount': float(self.rent_amount),
            'status': self.status,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_amenities:
            result['amenities'] = [ua.amenity.to_dict() for ua in self.amenities]
        
        return result
    
    def __repr__(self):
        return f'<Unit {self.unit_number}>'
