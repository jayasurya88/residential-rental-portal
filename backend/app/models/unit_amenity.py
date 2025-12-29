from app import db

class UnitAmenity(db.Model):
    __tablename__ = 'unit_amenities'
    
    id = db.Column(db.Integer, primary_key=True)
    unit_id = db.Column(db.Integer, db.ForeignKey('units.id'), nullable=False)
    amenity_id = db.Column(db.Integer, db.ForeignKey('amenities.id'), nullable=False)
    
    __table_args__ = (db.UniqueConstraint('unit_id', 'amenity_id'),)
    
    def to_dict(self):
        """Convert unit_amenity object to dictionary"""
        return {
            'id': self.id,
            'unit_id': self.unit_id,
            'amenity_id': self.amenity_id,
            'amenity': self.amenity.to_dict() if self.amenity else None
        }
    
    def __repr__(self):
        return f'<UnitAmenity Unit:{self.unit_id} Amenity:{self.amenity_id}>'
