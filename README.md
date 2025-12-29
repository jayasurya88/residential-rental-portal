# Residential Apartment Rental Portal

A full-stack web application for managing residential apartment rentals with separate portals for residents and administrators.

## Tech Stack

- **Frontend**: Angular 20, Tailwind CSS, HTML5
- **Backend**: Python Flask, PostgreSQL
- **Authentication**: JWT-based sessions
- **Deployment**: Docker, Docker Compose

## Project Structure

```
├── frontend/                 # Angular 20 application
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/   # Reusable components
│   │   │   ├── pages/        # Page components
│   │   │   ├── services/     # API services
│   │   │   └── models/       # Data models
│   │   └── ...
│   ├── package.json
│   └── angular.json
├── backend/                  # Flask REST API
│   ├── app/
│   │   ├── models/          # Database models
│   │   ├── routes/          # API routes
│   │   ├── utils/           # Utility functions
│   │   └── __init__.py
│   ├── migrations/          # Database migrations
│   ├── requirements.txt
│   └── run.py
├── docker-compose.yml        # Docker orchestration
├── Dockerfile.frontend       # Frontend container
├── Dockerfile.backend        # Backend container
└── README.md                # This file
```

## Features

### User Portal
- User registration and login
- Browse available apartments/flats
- View amenities (gym, pool, parking)
- Request bookings
- View booking status
- Profile management

### Admin Portal
- Manage towers and units
- Manage amenities
- Approve or decline bookings
- Manage tenants
- View occupancy reports
- View mock payment data

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.9+ (for local development)

### Running with Docker

1. Clone the repository
2. Run the application:
   ```bash
   docker-compose up --build
   ```
3. Access the applications:
   - User Portal: http://localhost:4200
   - Admin Portal: http://localhost:4201
   - Backend API: http://localhost:5000

### Demo Credentials

**Admin User:**
- Email: admin@kots.com
- Password: admin123

**Regular User:**
- Email: user@kots.com
- Password: user123

## API Documentation

### Authentication Endpoints
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout

### User Endpoints
- `GET /api/units` - Get available units
- `GET /api/units/:id` - Get unit details
- `POST /api/bookings` - Request booking
- `GET /api/bookings` - Get user bookings

### Admin Endpoints
- `GET /api/admin/units` - Manage units
- `POST /api/admin/units` - Create unit
- `PUT /api/admin/units/:id` - Update unit
- `GET /api/admin/bookings` - View all bookings
- `PUT /api/admin/bookings/:id` - Approve/decline booking

## Database Schema

The application uses PostgreSQL with the following main tables:
- `users` - User information and authentication
- `towers` - Building/tower information
- `units` - Individual apartment units
- `amenities` - Available amenities
- `bookings` - Booking requests and status
- `leases` - Active lease agreements

## Development

### Backend Development
```bash
cd backend
pip install -r requirements.txt
python run.py
```

### Frontend Development
```bash
cd frontend
npm install
ng serve
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is part of the KOTS Talent Nurture Program.
