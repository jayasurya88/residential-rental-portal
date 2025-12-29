from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, date
from app import db
from app.models.booking import Booking
from app.models.unit import Unit
from app.models.user import User

bookings_bp = Blueprint('bookings', __name__)

@bookings_bp.route('/', methods=['GET'])
@jwt_required()
def get_bookings():
    """Get bookings for current user or all bookings (admin)"""
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)
        
        # Query parameters
        status = request.args.get('status')
        
        if current_user.role == 'admin':
            # Admin can see all bookings
            query = Booking.query
            if status:
                query = query.filter(Booking.status == status)
            bookings = query.order_by(Booking.created_at.desc()).all()
        else:
            # Regular users can only see their own bookings
            query = Booking.query.filter_by(user_id=current_user_id)
            if status:
                query = query.filter(Booking.status == status)
            bookings = query.order_by(Booking.created_at.desc()).all()
        
        return jsonify({
            'bookings': [booking.to_dict() for booking in bookings]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get bookings', 'details': str(e)}), 500

@bookings_bp.route('/<int:booking_id>', methods=['GET'])
@jwt_required()
def get_booking(booking_id):
    """Get booking by ID"""
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)
        
        booking = Booking.query.get(booking_id)
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        # Check access permissions
        if current_user.role != 'admin' and booking.user_id != current_user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify({
            'booking': booking.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get booking', 'details': str(e)}), 500

@bookings_bp.route('/', methods=['POST'])
@jwt_required()
def create_booking():
    """Create a new booking request"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        if not data.get('unit_id'):
            return jsonify({'error': 'Unit ID is required'}), 400
        
        unit_id = data['unit_id']
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        # Check if unit exists and is available
        unit = Unit.query.get(unit_id)
        if not unit:
            return jsonify({'error': 'Unit not found'}), 404
        
        if unit.status != 'available':
            return jsonify({'error': 'Unit is not available for booking'}), 400
        
        # Parse dates if provided
        if start_date:
            try:
                start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400
        
        if end_date:
            try:
                end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400
        
        # Validate date range
        if start_date and end_date and start_date >= end_date:
            return jsonify({'error': 'End date must be after start date'}), 400
        
        # Check if user already has a pending booking for this unit
        existing_booking = Booking.query.filter_by(
            user_id=current_user_id,
            unit_id=unit_id,
            status='pending'
        ).first()
        
        if existing_booking:
            return jsonify({'error': 'You already have a pending booking for this unit'}), 400
        
        # Create new booking
        booking = Booking(
            user_id=current_user_id,
            unit_id=unit_id,
            requested_date=date.today(),
            start_date=start_date,
            end_date=end_date,
            status='pending'
        )
        
        db.session.add(booking)
        db.session.commit()
        
        return jsonify({
            'message': 'Booking request submitted successfully',
            'booking': booking.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create booking', 'details': str(e)}), 500

@bookings_bp.route('/<int:booking_id>', methods=['PUT'])
@jwt_required()
def update_booking(booking_id):
    """Update booking (cancel for users, approve/decline for admin)"""
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)
        
        booking = Booking.query.get(booking_id)
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        data = request.get_json()
        new_status = data.get('status')
        admin_notes = data.get('admin_notes')
        
        if not new_status:
            return jsonify({'error': 'Status is required'}), 400
        
        # Validate status based on user role
        if current_user.role != 'admin':
            # Regular users can only cancel their own bookings
            if booking.user_id != current_user_id:
                return jsonify({'error': 'Access denied'}), 403
            
            if new_status not in ['cancelled']:
                return jsonify({'error': 'You can only cancel bookings'}), 400
        else:
            # Admin can approve or decline bookings
            if new_status not in ['approved', 'declined']:
                return jsonify({'error': 'Invalid status for admin'}), 400
        
        # Update booking
        booking.status = new_status
        
        if admin_notes and current_user.role == 'admin':
            booking.admin_notes = admin_notes
        
        # If booking is approved, update unit status
        if new_status == 'approved':
            booking.unit.status = 'occupied'
            
            # Create lease (simplified - in real scenario would have more details)
            from app.models.lease import Lease
            lease = Lease(
                booking_id=booking.id,
                tenant_id=booking.user_id,
                unit_id=booking.unit_id,
                start_date=booking.start_date or date.today(),
                end_date=booking.end_date or date(date.today().year + 1, date.today().month, date.today().day),
                monthly_rent=booking.unit.rent_amount,
                security_deposit=booking.unit.rent_amount * 2,  # 2 months rent as security
                status='active'
            )
            db.session.add(lease)
        
        # If booking is cancelled or declined, make unit available again
        elif new_status in ['cancelled', 'declined']:
            if booking.unit.status == 'occupied':
                booking.unit.status = 'available'
        
        db.session.commit()
        
        return jsonify({
            'message': f'Booking {new_status} successfully',
            'booking': booking.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update booking', 'details': str(e)}), 500

@bookings_bp.route('/<int:booking_id>', methods=['DELETE'])
@jwt_required()
def delete_booking(booking_id):
    """Delete booking (admin only or own pending bookings)"""
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)
        
        booking = Booking.query.get(booking_id)
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        # Check permissions
        if current_user.role != 'admin' and booking.user_id != current_user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        # Regular users can only delete their pending bookings
        if current_user.role != 'admin' and booking.status != 'pending':
            return jsonify({'error': 'Cannot delete booking in current status'}), 400
        
        db.session.delete(booking)
        db.session.commit()
        
        return jsonify({
            'message': 'Booking deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete booking', 'details': str(e)}), 500
