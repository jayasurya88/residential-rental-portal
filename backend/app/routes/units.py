from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.unit import Unit
from app.models.tower import Tower
from app.models.amenity import Amenity
from app.models.unit_amenity import UnitAmenity

units_bp = Blueprint('units', __name__)

@units_bp.route('/', methods=['GET'])
def get_units():
    """Get all available units with optional filtering"""
    try:
        # Query parameters
        tower_id = request.args.get('tower_id', type=int)
        bedroom_count = request.args.get('bedroom_count', type=int)
        min_rent = request.args.get('min_rent', type=float)
        max_rent = request.args.get('max_rent', type=float)
        status = request.args.get('status', 'available')
        include_amenities = request.args.get('include_amenities', 'false').lower() == 'true'
        
        # Build query
        query = Unit.query
        
        if tower_id:
            query = query.filter(Unit.tower_id == tower_id)
        if bedroom_count:
            query = query.filter(Unit.bedroom_count == bedroom_count)
        if min_rent:
            query = query.filter(Unit.rent_amount >= min_rent)
        if max_rent:
            query = query.filter(Unit.rent_amount <= max_rent)
        if status:
            query = query.filter(Unit.status == status)
        
        units = query.all()
        
        return jsonify({
            'units': [unit.to_dict(include_amenities=include_amenities) for unit in units]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get units', 'details': str(e)}), 500

@units_bp.route('/<int:unit_id>', methods=['GET'])
def get_unit(unit_id):
    """Get unit by ID"""
    try:
        include_amenities = request.args.get('include_amenities', 'true').lower() == 'true'
        
        unit = Unit.query.get(unit_id)
        if not unit:
            return jsonify({'error': 'Unit not found'}), 404
        
        return jsonify({
            'unit': unit.to_dict(include_amenities=include_amenities)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get unit', 'details': str(e)}), 500

@units_bp.route('/', methods=['POST'])
@jwt_required()
def create_unit():
    """Create a new unit (admin only)"""
    try:
        current_user_id = get_jwt_identity()
        from app.models.user import User
        current_user = User.query.get(current_user_id)
        
        if not current_user or current_user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['tower_id', 'unit_number', 'floor_number', 'bedroom_count', 'bathroom_count', 'area_sqft', 'rent_amount']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if tower exists
        tower = Tower.query.get(data['tower_id'])
        if not tower:
            return jsonify({'error': 'Tower not found'}), 404
        
        # Check if unit number already exists in the tower
        existing_unit = Unit.query.filter_by(
            tower_id=data['tower_id'],
            unit_number=data['unit_number']
        ).first()
        if existing_unit:
            return jsonify({'error': 'Unit number already exists in this tower'}), 400
        
        # Create new unit
        unit = Unit(
            tower_id=data['tower_id'],
            unit_number=data['unit_number'],
            floor_number=data['floor_number'],
            bedroom_count=data['bedroom_count'],
            bathroom_count=data['bathroom_count'],
            area_sqft=data['area_sqft'],
            rent_amount=data['rent_amount'],
            status=data.get('status', 'available'),
            description=data.get('description')
        )
        
        db.session.add(unit)
        db.session.commit()
        
        # Add amenities if provided
        if 'amenity_ids' in data:
            for amenity_id in data['amenity_ids']:
                amenity = Amenity.query.get(amenity_id)
                if amenity:
                    unit_amenity = UnitAmenity(unit_id=unit.id, amenity_id=amenity_id)
                    db.session.add(unit_amenity)
            db.session.commit()
        
        return jsonify({
            'message': 'Unit created successfully',
            'unit': unit.to_dict(include_amenities=True)
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create unit', 'details': str(e)}), 500

@units_bp.route('/<int:unit_id>', methods=['PUT'])
@jwt_required()
def update_unit(unit_id):
    """Update unit (admin only)"""
    try:
        current_user_id = get_jwt_identity()
        from app.models.user import User
        current_user = User.query.get(current_user_id)
        
        if not current_user or current_user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        unit = Unit.query.get(unit_id)
        if not unit:
            return jsonify({'error': 'Unit not found'}), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'unit_number' in data:
            # Check if new unit number conflicts with existing unit
            existing_unit = Unit.query.filter_by(
                tower_id=unit.tower_id,
                unit_number=data['unit_number']
            ).filter(Unit.id != unit_id).first()
            if existing_unit:
                return jsonify({'error': 'Unit number already exists in this tower'}), 400
            unit.unit_number = data['unit_number']
        
        if 'floor_number' in data:
            unit.floor_number = data['floor_number']
        if 'bedroom_count' in data:
            unit.bedroom_count = data['bedroom_count']
        if 'bathroom_count' in data:
            unit.bathroom_count = data['bathroom_count']
        if 'area_sqft' in data:
            unit.area_sqft = data['area_sqft']
        if 'rent_amount' in data:
            unit.rent_amount = data['rent_amount']
        if 'status' in data:
            unit.status = data['status']
        if 'description' in data:
            unit.description = data['description']
        
        db.session.commit()
        
        # Update amenities if provided
        if 'amenity_ids' in data:
            # Remove existing amenities
            UnitAmenity.query.filter_by(unit_id=unit_id).delete()
            
            # Add new amenities
            for amenity_id in data['amenity_ids']:
                amenity = Amenity.query.get(amenity_id)
                if amenity:
                    unit_amenity = UnitAmenity(unit_id=unit_id, amenity_id=amenity_id)
                    db.session.add(unit_amenity)
            
            db.session.commit()
        
        return jsonify({
            'message': 'Unit updated successfully',
            'unit': unit.to_dict(include_amenities=True)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update unit', 'details': str(e)}), 500

@units_bp.route('/<int:unit_id>', methods=['DELETE'])
@jwt_required()
def delete_unit(unit_id):
    """Delete unit (admin only)"""
    try:
        current_user_id = get_jwt_identity()
        from app.models.user import User
        current_user = User.query.get(current_user_id)
        
        if not current_user or current_user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        unit = Unit.query.get(unit_id)
        if not unit:
            return jsonify({'error': 'Unit not found'}), 404
        
        db.session.delete(unit)
        db.session.commit()
        
        return jsonify({
            'message': 'Unit deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete unit', 'details': str(e)}), 500

@units_bp.route('/towers', methods=['GET'])
def get_towers():
    """Get all towers"""
    try:
        towers = Tower.query.all()
        return jsonify({
            'towers': [tower.to_dict() for tower in towers]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get towers', 'details': str(e)}), 500

@units_bp.route('/amenities', methods=['GET'])
def get_amenities():
    """Get all amenities"""
    try:
        amenities = Amenity.query.all()
        return jsonify({
            'amenities': [amenity.to_dict() for amenity in amenities]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get amenities', 'details': str(e)}), 500
