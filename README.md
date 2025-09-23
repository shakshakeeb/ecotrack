# EcoTrack

A comprehensive personal carbon footprint management platform that helps users track, analyse, and reduce their environmental impact through data-driven insights.

## Project Overview

EcoTrack is a full-stack web application that enables users to monitor their carbon footprint across multiple activity categories including transportation, energy consumption, and food choices. The platform automatically calculates CO2 emissions using real-world emission factors and provides personalised recommendations for reducing environmental impact.

## Features

### Completed ✅
- **User Authentication**: Secure JWT-based registration and login system
- **Multi-Category Carbon Tracking**: Track emissions from transport, energy, and food activities
- **Automatic CO2 Calculations**: Real-time emission calculations using UK government emission factors
- **Personal Analytics**: Detailed statistics, progress tracking, and category breakdowns
- **Smart Insights**: Context-aware recommendations for reducing carbon footprint
- **Interactive API Documentation**: Auto-generated Swagger UI for easy testing
- **Data Management**: Full CRUD operations for carbon entries and user profiles

### Coming Soon 🚧
- React/Next.js frontend interface
- Data visualisation dashboards
- Social features and community challenges
- Mobile-responsive design

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework with automatic API documentation
- **SQLAlchemy**: ORM for database operations and relationships
- **PostgreSQL**: Primary database for data persistence
- **JWT**: Token-based authentication system
- **Pydantic**: Data validation and serialisation
- **Bcrypt**: Secure password hashing
- **Uvicorn**: ASGI server for development and production

### Development Tools
- **Alembic**: Database migrations
- **Pytest**: Testing framework
- **Redis**: Caching and session management (configured)

## Getting Started

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis (optional, for caching)

### macOS Installation
```bash
# Install dependencies
brew install postgresql@15 python@3.11 redis

# Start services
brew services start postgresql@15
brew services start redis
```

### Setup Instructions

1. **Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/ecotrack.git
cd ecotrack
```

2. **Set up virtual environment**
```bash
python3.11 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
cd backend
pip install -r requirements.txt
```

4. **Configure database**
```bash
# Create PostgreSQL user and database
psql postgres
CREATE USER ecotrack WITH PASSWORD 'password';
CREATE DATABASE ecotrack_db OWNER ecotrack;
GRANT ALL PRIVILEGES ON DATABASE ecotrack_db TO ecotrack;
\q
```

5. **Set up environment variables**
```bash
# Create .env file in backend directory
cat > .env << 'EOF'
DATABASE_URL=postgresql://ecotrack:password@localhost/ecotrack_db
SECRET_KEY=your-super-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
ALGORITHM=HS256
REDIS_URL=redis://localhost:6379/0
ENVIRONMENT=development
DEBUG=true
EOF
```

6. **Start the development server**
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

7. **Access the application**
- API: http://localhost:8000
- Interactive Documentation: http://localhost:8000/api/v1/docs
- Alternative Docs: http://localhost:8000/api/v1/redoc

## API Usage

### Authentication
1. **Register**: `POST /api/v1/auth/register`
2. **Login**: `POST /api/v1/auth/login` (returns JWT token)
3. **Use token**: Add `Authorisation: Bearer <token>` header to authenticated requests

### Quick Example
```bash
# Register a user
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "username": "testuser", "password": "securepass"}'

# Login and get token
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=securepass"

# Track carbon footprint
curl -X POST "http://localhost:8000/api/v1/carbon/entries" \
  -H "Authorisation: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{"activity_type": "transport", "transport_mode": "car", "distance_km": 25.5}'
```

## Carbon Tracking Categories

### Transport
- **Car, Bus, Train, Flight**: Calculated by distance (kg CO2 per km)
- **Bike, Walk**: Zero direct emissions
- **Emission factors**: Based on UK Department for Transport data

### Energy
- **Electricity consumption**: kWh × grid emission factor
- **Energy sources**: UK grid, solar, wind with different factors
- **Calculation**: 0.233 kg CO2/kWh for UK grid average

### Food
- **Meal categories**: Beef, lamb, pork, chicken, fish, vegetarian, vegan
- **Emission factors**: kg CO2 per kg food (lifecycle analysis)
- **Portion estimation**: Average 0.5kg per meal

## Development

### Project Structure
```
ecotrack/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # API route handlers
│   │   ├── core/            # Configuration and security
│   │   ├── models/          # SQLAlchemy database models
│   │   ├── schemas/         # Pydantic validation schemas
│   │   ├── utils/           # Business logic utilities
│   │   └── main.py          # FastAPI application
│   ├── requirements.txt
│   └── .env
└── README.md
```

### Testing
```bash
# Run the API server
python -m uvicorn app.main:app --reload

# Access interactive documentation
open http://localhost:8000/api/v1/docs
```

### Database Migrations
```bash
# Initialise migrations (if needed)
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head
```

## Deployment

The application is production-ready with:
- Environment-based configuration
- Secure authentication system
- Input validation and error handling
- Database connection pooling
- CORS configuration for frontend integration

For production deployment, ensure:
- Change `SECRET_KEY` to a secure random value
- Set `DEBUG=false`
- Use production database credentials
- Configure proper CORS origins

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- UK Department for Business, Energy & Industrial Strategy for emission factors
- FastAPI community for excellent framework and documentation
- PostgreSQL and SQLAlchemy for robust data management