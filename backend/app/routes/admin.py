from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.tower import Tower
from app.models.amenity import Amenity
from app.models.booking import Booking
from app.models.lease import Lease
from app.models.payment import Payment
from app.models.unit import Unit
from sqlalchemy import func, extract

admin_bp = Blueprint('admin', __name__)

def admin_required():
    """Decorator to check if user is admin"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    if not current_user or current_user.role != 'admin':
        return False
    return True

@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard():
    """Get admin dashboard statistics"""
    try:
        if not admin_required():
            return jsonify({'error': 'Admin access required'}), 403
        
        # Get counts
        total_users = User.query.count()
        total_units = Unit.query.count()
        available_units = Unit.query.filter_by(status='available').count()
        occupied_units = Unit.query.filter_by(status='occupied').count()
        pending_bookings = Booking.query.filter_by(status='pending').count()
        active_leases = Lease.query.filter_by(status='active').count()
        
        # Get recent bookings
        recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(5).all()
        
        # Get occupancy rate
        occupancy_rate = (occupied_units / total_units * 100) if total_units > 0 else 0
        
        # Get monthly revenue (mock data)
        monthly_revenue = db.session.query(func.sum(Payment.amount)).filter(
            Payment.status == 'paid',
            extract('month', Payment.payment_date) == extract('month', func.current_date()),
            extract('year', Payment.payment_date) == extract('year', func.current_date())
        ).scalar() or 0
        
        return jsonify({
            'dashboard': {
                'total_users': total_users,
                'total_units': total_units,
                'available_units': available_units,
                'occupied_units': occupied_units,
                'pending_bookings': pending_bookings,
                'active_leases': active_leases,
                'occupancy_rate': round(occupancy_rate, 2),
                'monthly_revenue': float(monthly_revenue),
                'recent_bookings': [booking.to_dict() for booking in recent_bookings]
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get dashboard data', 'details': str(e)}), 500

@admin_bp.route('/towers', methods=['POST'])
@jwt_required()
def create_tower():
    """Create a new tower"""
    try:
        if not admin_required():
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'address']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        tower = Tower(
            name=data['name'],
            address=data['address'],
            description=data.get('description'),
            total_floors=data.get('total_floors'),
            year_built=data.get('year_built')
        )
        
        db.session.add(tower)
        db.session.commit()
        
        return jsonify({
            'message': 'Tower created successfully',
            'tower': tower.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create tower', 'details': str(e)}), 500

@admin_bp.route('/towers/<int:tower_id>', methods=['PUT'])
@jwt_required()
def update_tower(tower_id):
    """Update tower"""
    try:
        if not admin_required():
            return jsonify({'error': 'Admin access required'}), 403
        
        tower = Tower.query.get(tower_id)
        if not tower:
            return jsonify({'error': 'Tower not found'}), 404
        
        data = request.get_json()
        
        if 'name' in data:
            tower.name = data['name']
        if 'address' in data:
            tower.address = data['address']
        if 'description' in data:
            tower.description = data['description']
        if 'total_floors' in data:
            tower.total_floors = data['total_floors']
        if 'year_built' in data:
            tower.year_built = data['year_built']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Tower updated successfully',
            'tower': tower.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update tower', 'details': str(e)}), 500

@admin_bp.route('/towers/<int:tower_id>', methods=['DELETE'])
@jwt_required()
def delete_tower(tower_id):
    """Delete tower"""
    try:
        if not admin_required():
            return jsonify({'error': 'Admin access required'}), 403
        
        tower = Tower.query.get(tower_id)
        if not tower:
            return jsonify({'error': 'Tower not found'}), 404
        
        # Check if tower has units
        if tower.units:
            return jsonify({'error': 'Cannot delete tower with existing units'}), 400
        
        db.session.delete(tower)
        db.session.commit()
        
        return jsonify({
            'message': 'Tower deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete tower', 'details': str(e)}), 500

@admin_bp.route('/amenities', methods=['POST'])
@jwt_required()
def create_amenity():
    """Create a new amenity"""
    try:
        if not admin_required():
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'type']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        amenity = Amenity(
            name=data['name'],
            description=data.get('description'),
            type=data['type'],
            available_hours=data.get('available_hours')
        )
        
        db.session.add(amenity)
        db.session.commit()
        
        return jsonify({
            'message': 'Amenity created successfully',
            'amenity': amenity.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create amenity', 'details': str(e)}), 500

@admin_bp.route('/amenities/<int:amenity_id>', methods=['PUT'])
@jwt_required()
def update_amenity(amenity_id):
    """Update amenity"""
    try:
        if not admin_required():
            return jsonify({'error': 'Admin access required'}), 403
        
        amenity = Amenity.query.get(amenity_id)
        if not amenity:
            return jsonify({'error': 'Amenity not found'}), 404
        
        data = request.get_json()
        
        if 'name' in data:
            amenity.name = data['name']
        if 'description' in data:
            amenity.description = data['description']
        if 'type' in data:
            amenity.type = data['type']
        if 'available_hours' in data:
            amenity.available_hours = data['available_hours']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Amenity updated successfully',
            'amenity': amenity.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update amenity', 'details': str(e)}), 500

@admin_bp.route('/amenities/<int:amenity_id>', methods=['DELETE'])
@jwt_required()
def delete_amenity(amenity_id):
    """Delete amenity"""
    try:
        if not admin_required():
            return jsonify({'error': 'Admin access required'}), 403
        
        amenity = Amenity.query.get(amenity_id)
        if not amenity:
            return jsonify({'error': 'Amenity not found'}), 404
        
        db.session.delete(amenity)
        db.session.commit()
        
        return jsonify({
            'message': 'Amenity deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete amenity', 'details': str(e)}), 500

@admin_bp.route('/reports/occupancy', methods=['GET'])
@jwt_required()
def get_occupancy_report():
    """Get occupancy report"""
    try:
        if not admin_required():
            return jsonify({'error': 'Admin access required'}), 403
        
        # Get occupancy by tower
        tower_occupancy = db.session.query(
            Tower.name,
            func.count(Unit.id).label('total_units'),
            func.sum(func.case([(Unit.status == 'occupied', 1)], else_=0)).label('occupied_units')
        ).join(Unit).group_by(Tower.id, Tower.name).all()
        
        report_data = []
        for tower_name, total, occupied in tower_occupancy:
            occupancy_rate = (occupied / total * 100) if total > 0 else 0
            report_data.append({
                'tower_name': tower_name,
                'total_units': total,
                'occupied_units': occupied,
                'available_units': total - occupied,
                'occupancy_rate': round(occupancy_rate, 2)
            })
        
        return jsonify({
            'occupancy_report': report_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to generate occupancy report', 'details': str(e)}), 500

@admin_bp.route('/reports/payments', methods=['GET'])
@jwt_required()
def get_payment_report():
    """Get payment report"""
    try:
        if not admin_required():
            return jsonify({'error': 'Admin access required'}), 403
        
        # Get recent payments
        recent_payments = Payment.query.order_by(Payment.created_at.desc()).limit(20).all()
        
        # Get payment summary
        payment_summary = db.session.query(
            Payment.status,
            func.count(Payment.id).label('count'),
            func.sum(Payment.amount).label('total_amount')
        ).group_by(Payment.status).all()
        
        summary_data = {}
        for status, count, total in payment_summary:
            summary_data[status] = {
                'count': count,
                'total_amount': float(total) if total else 0
            }
        
        return jsonify({
            'payment_summary': summary_data,
            'recent_payments': [payment.to_dict() for payment in recent_payments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to generate payment report', 'details': str(e)}), 500
