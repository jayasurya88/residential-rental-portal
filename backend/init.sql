-- KOTS Residential Apartment Rental Portal Database Schema

-- Users table for authentication and user management
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    role VARCHAR(20) DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Towers table for building information
CREATE TABLE IF NOT EXISTS towers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    description TEXT,
    total_floors INTEGER,
    year_built INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Units table for individual apartment units
CREATE TABLE IF NOT EXISTS units (
    id SERIAL PRIMARY KEY,
    tower_id INTEGER REFERENCES towers(id) ON DELETE CASCADE,
    unit_number VARCHAR(20) NOT NULL,
    floor_number INTEGER NOT NULL,
    bedroom_count INTEGER NOT NULL,
    bathroom_count INTEGER NOT NULL,
    area_sqft INTEGER NOT NULL,
    rent_amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'available' CHECK (status IN ('available', 'occupied', 'maintenance')),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(tower_id, unit_number)
);

-- Amenities table for available amenities
CREATE TABLE IF NOT EXISTS amenities (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    type VARCHAR(50) NOT NULL, -- 'gym', 'pool', 'parking', 'security', etc.
    available_hours TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Unit amenities mapping table
CREATE TABLE IF NOT EXISTS unit_amenities (
    id SERIAL PRIMARY KEY,
    unit_id INTEGER REFERENCES units(id) ON DELETE CASCADE,
    amenity_id INTEGER REFERENCES amenities(id) ON DELETE CASCADE,
    UNIQUE(unit_id, amenity_id)
);

-- Bookings table for rental requests
CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    unit_id INTEGER REFERENCES units(id) ON DELETE CASCADE,
    requested_date DATE NOT NULL,
    start_date DATE,
    end_date DATE,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'declined', 'cancelled')),
    admin_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Leases table for active rental agreements
CREATE TABLE IF NOT EXISTS leases (
    id SERIAL PRIMARY KEY,
    booking_id INTEGER REFERENCES bookings(id) ON DELETE CASCADE,
    tenant_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    unit_id INTEGER REFERENCES units(id) ON DELETE CASCADE,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    monthly_rent DECIMAL(10,2) NOT NULL,
    security_deposit DECIMAL(10,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'expired', 'terminated')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Payments table for tracking rent payments
CREATE TABLE IF NOT EXISTS payments (
    id SERIAL PRIMARY KEY,
    lease_id INTEGER REFERENCES leases(id) ON DELETE CASCADE,
    amount DECIMAL(10,2) NOT NULL,
    payment_date DATE NOT NULL,
    due_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'paid', 'overdue', 'cancelled')),
    payment_method VARCHAR(50),
    transaction_id VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample data
INSERT INTO users (email, password_hash, first_name, last_name, phone, role) VALUES
('admin@kots.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.Gm.F5e', 'Admin', 'User', '9876543210', 'admin'),
('user@kots.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.Gm.F5e', 'John', 'Doe', '9876543211', 'user');

INSERT INTO towers (name, address, description, total_floors, year_built) VALUES
('KOTS Tower A', '123 Main Street, Bangalore', 'Premium residential tower with modern amenities', 20, 2020),
('KOTS Tower B', '456 Park Avenue, Bangalore', 'Luxury apartments with city views', 15, 2021);

INSERT INTO amenities (name, description, type, available_hours) VALUES
('Gym', 'Fully equipped fitness center', 'gym', '6:00 AM - 10:00 PM'),
('Swimming Pool', 'Olympic size swimming pool', 'pool', '6:00 AM - 8:00 PM'),
('Parking', 'Covered parking spaces', 'parking', '24/7'),
('Security', '24/7 security surveillance', 'security', '24/7'),
('Club House', 'Community hall for events', 'clubhouse', '9:00 AM - 9:00 PM');

INSERT INTO units (tower_id, unit_number, floor_number, bedroom_count, bathroom_count, area_sqft, rent_amount, status, description) VALUES
(1, 'A-101', 1, 2, 2, 1200, 25000.00, 'available', 'Spacious 2BHK with garden view'),
(1, 'A-102', 1, 2, 2, 1200, 25000.00, 'available', 'Spacious 2BHK with garden view'),
(1, 'A-201', 2, 3, 2, 1500, 35000.00, 'available', 'Premium 3BHK with city view'),
(1, 'A-301', 3, 1, 1, 800, 18000.00, 'occupied', 'Cozy 1BHK apartment'),
(2, 'B-501', 5, 3, 3, 1800, 45000.00, 'available', 'Luxury 3BHK with balcony'),
(2, 'B-601', 6, 2, 2, 1300, 28000.00, 'available', 'Modern 2BHK with pool view');

INSERT INTO unit_amenities (unit_id, amenity_id) VALUES
(1, 1), (1, 3), (1, 4),
(2, 1), (2, 3), (2, 4),
(3, 1), (3, 2), (3, 3), (3, 4), (3, 5),
(4, 3), (4, 4),
(5, 1), (5, 2), (5, 3), (5, 4), (5, 5),
(6, 1), (6, 2), (6, 3), (6, 4);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_units_tower_id ON units(tower_id);
CREATE INDEX IF NOT EXISTS idx_units_status ON units(status);
CREATE INDEX IF NOT EXISTS idx_bookings_user_id ON bookings(user_id);
CREATE INDEX IF NOT EXISTS idx_bookings_unit_id ON bookings(unit_id);
CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(status);
CREATE INDEX IF NOT EXISTS idx_leases_tenant_id ON leases(tenant_id);
CREATE INDEX IF NOT EXISTS idx_leases_unit_id ON leases(unit_id);
CREATE INDEX IF NOT EXISTS idx_payments_lease_id ON payments(lease_id);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- Create function to automatically update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at columns
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_towers_updated_at BEFORE UPDATE ON towers FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_units_updated_at BEFORE UPDATE ON units FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_bookings_updated_at BEFORE UPDATE ON bookings FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_leases_updated_at BEFORE UPDATE ON leases FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_payments_updated_at BEFORE UPDATE ON payments FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
