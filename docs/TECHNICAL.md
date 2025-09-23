# EcoTrack Technical Documentation
*Version 1.0.0 - December 2024*

## System Architecture

### High-Level Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Database      │
│   (Future)      │◄──►│   FastAPI       │◄──►│   PostgreSQL    │
│   React/Next.js │    │   Python 3.11   │    │   15+           │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                       ┌─────────────────┐
                       │   Redis         │
                       │   (Caching)     │
                       └─────────────────┘
```

### Backend Architecture
```
app/
├── main.py              # FastAPI application entry point
├── core/                # Core system components
│   ├── config.py       # Environment configuration
│   ├── database.py     # Database connection and session management
│   └── security.py     # Authentication and JWT utilities
├── models/              # SQLAlchemy database models
│   ├── user.py         # User account model
│   └── carbon.py       # Carbon tracking models and enums
├── schemas/             # Pydantic validation schemas
│   ├── user.py         # User API schemas
│   └── carbon.py       # Carbon API schemas
├── api/                 # API route handlers
│   ├── deps.py         # Dependency injection functions
│   └── v1/             # API version 1 routes
│       ├── auth.py     # Authentication endpoints
│       ├── users.py    # User management endpoints
│       └── carbon.py   # Carbon tracking endpoints
└── utils/               # Business logic utilities
    └── carbon_calculator.py  # CO2 emission calculations
```

## Components

### FastAPI Application (main.py)
- **Purpose**: Main application entry point and configuration
- **Implementation**: FastAPI instance with middleware, CORS, and route registration
- **Dependencies**: All API routers, database models, configuration

### Core Configuration (core/config.py)
- **Purpose**: Environment-based application configuration
- **Implementation**: Pydantic Settings for type-safe configuration management
- **Features**: Database URLs, JWT settings, debug modes, environment variables

### Database Layer (core/database.py)
- **Purpose**: Database connection and session management
- **Implementation**: SQLAlchemy engine, session factory, dependency injection
- **Pattern**: Database sessions automatically managed per request

### Security System (core/security.py)
- **Purpose**: Authentication, authorisation, and password management
- **Implementation**: JWT token creation/verification, bcrypt password hashing
- **Features**: Token expiration, secure password storage, user verification

### Data Models (models/)
- **User Model**: Account management, profile data, relationships
- **Carbon Models**: Activity tracking, emission factors, categorization
- **Relationships**: One-to-many (User → CarbonEntry), proper foreign keys

### API Schemas (schemas/)
- **Purpose**: Request/response validation and serialisation
- **Implementation**: Pydantic models with type validation
- **Features**: Input sanitisation, output formatting, error handling

### Business Logic (utils/carbon_calculator.py)
- **Purpose**: CO2 emission calculations using real-world factors
- **Implementation**: Activity-specific calculation functions
- **Data Source**: UK government emission factors, international standards

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    username VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    full_name VARCHAR,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE,
    monthly_carbon_target FLOAT DEFAULT 2.0,
    location VARCHAR
);
```

### Carbon Entries Table
```sql
CREATE TABLE carbon_entries (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) NOT NULL,
    activity_type VARCHAR NOT NULL,  -- 'transport', 'energy', 'food'
    description VARCHAR,
    carbon_amount FLOAT NOT NULL,    -- Calculated CO2 in kg
    date_recorded TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Transport fields
    transport_mode VARCHAR,          -- 'car', 'bus', 'train', etc.
    distance_km FLOAT,
    
    -- Energy fields
    energy_kwh FLOAT,
    energy_source VARCHAR,           -- 'uk_grid', 'solar', 'wind'
    
    -- Food fields
    meal_type VARCHAR,               -- 'breakfast', 'lunch', 'dinner'
    food_category VARCHAR            -- 'beef', 'vegetarian', 'vegan'
);
```

### Emission Factors Table
```sql
CREATE TABLE emission_factors (
    id SERIAL PRIMARY KEY,
    category VARCHAR NOT NULL,       -- 'transport', 'energy', 'food'
    subcategory VARCHAR NOT NULL,    -- 'car', 'electricity', 'beef'
    factor_kg_co2 FLOAT NOT NULL,    -- kg CO2 per unit
    unit VARCHAR NOT NULL,           -- 'km', 'kwh', 'kg'
    region VARCHAR DEFAULT 'UK',
    source VARCHAR,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### Database Indexes
```sql
CREATE INDEX idx_carbon_entries_user_id ON carbon_entries(user_id);
CREATE INDEX idx_carbon_entries_activity_type ON carbon_entries(activity_type);
CREATE INDEX idx_carbon_entries_date ON carbon_entries(date_recorded);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
```

## API Reference

### Authentication Flow
1. **Registration**: User provides email, username, password
2. **Password Hashing**: Bcrypt with salt for secure storage
3. **Login**: Username/password verification
4. **Token Generation**: JWT with user identifier and expiration
5. **Token Usage**: Bearer token in Authorisation header
6. **Token Verification**: JWT signature and expiration validation

### Carbon Calculation Logic

#### Transport Emissions
```python
emissions = distance_km * emission_factor
```
**Factors (kg CO2/km):**
- Car: 0.171
- Bus: 0.089  
- Train: 0.041
- Flight: 0.255

#### Energy Emissions  
```python
emissions = energy_kwh * grid_factor
```
**Factors (kg CO2/kWh):**
- UK Grid: 0.233
- Solar: 0.045
- Wind: 0.011

#### Food Emissions
```python
emissions = meal_weight * food_factor
```
**Factors (kg CO2/kg food):**
- Beef: 27.0
- Lamb: 39.0
- Chicken: 6.9
- Vegetarian: 2.0

### Data Validation
- **Email validation** using Pydantic EmailStr
- **Activity type enums** prevent invalid categories
- **Numeric validation** ensures positive values for distances, energy
- **Required field validation** enforces data completeness
- **JWT token validation** prevents unauthorised access

## Security Considerations

### Authentication Security
- **JWT tokens**: Stateless, signed with secret key
- **Token expiration**: 30-minute default lifetime
- **Password hashing**: Bcrypt with automatic salt generation
- **CORS configuration**: Restricts cross-origin requests

### Input Validation
- **SQL injection prevention**: SQLAlchemy ORM parameter binding
- **Data sanitisation**: Pydantic automatic validation
- **Type safety**: Strong typing throughout application
- **Request size limits**: FastAPI built-in protections

### Production Hardening
- **Secret key rotation**: Environment-based configuration
- **HTTPS enforcement**: TLS certificate requirements
- **Rate limiting**: Request throttling (not yet implemented)
- **Error handling**: Generic error messages to prevent information leakage

## Performance Optimisations

### Database
- **Connection pooling**: SQLAlchemy managed connections
- **Query optimisation**: Proper indexing on frequently queried fields
- **Lazy loading**: Efficient relationship loading
- **Batch operations**: Bulk inserts for large datasets

### API Response
- **Pagination**: Configurable limits on large result sets
- **Field selection**: Only return requested data
- **Response compression**: Gzip compression enabled
- **Caching headers**: HTTP cache control for static content

## Deployment

### Development Environment
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Environment
```bash
# Using Gunicorn with Uvicorn workers
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

### Environment Variables (Production)
```bash
DATABASE_URL=postgresql://user:pass@db:5432/ecotrack_prod
SECRET_KEY=complex-secret-key-minimum-32-characters
ACCESS_TOKEN_EXPIRE_MINUTES=30
ENVIRONMENT=production
DEBUG=false
REDIS_URL=redis://redis:6379/0
```

## Testing Strategy

### Unit Tests
- **Model validation**: SQLAlchemy model creation and constraints
- **Business logic**: Carbon calculation accuracy
- **Authentication**: JWT token generation and verification
- **API schemas**: Request/response validation

### Integration Tests
- **API endpoints**: Full request/response cycle testing
- **Database operations**: CRUD functionality verification
- **Authentication flow**: End-to-end user registration and login

### Load Testing
- **Concurrent users**: Multiple simultaneous requests
- **Database performance**: Query response times under load
- **Memory usage**: Application resource consumption

## Monitoring and Logging

### Application Metrics
- **Request response times**: API endpoint performance
- **Database query performance**: Slow query identification
- **Authentication success rates**: Security monitoring
- **Carbon calculation accuracy**: Business logic validation

### Error Tracking
- **Exception logging**: Structured error information
- **HTTP status codes**: Request success/failure tracking
- **Database connection errors**: Connection pool monitoring
- **JWT token validation failures**: Security event tracking

## Changelog

### v1.0.0 (December 2024)
**Core Features:**
- User registration and JWT authentication system
- Multi-category carbon footprint tracking (transport, energy, food)
- Automatic CO2 emission calculations using real-world factors
- Personal analytics and progress tracking
- RESTful API with comprehensive documentation

**Technical Implementation:**
- FastAPI framework with async support
- PostgreSQL database with SQLAlchemy ORM
- Pydantic data validation and serialisation
- JWT-based stateless authentication
- Comprehensive error handling and validation

**Database Schema:**
- Users table with profile management
- Carbon entries with activity categorisation
- Emission factors table for calculation data
- Proper indexing for query performance

**Security Features:**
- Bcrypt password hashing with salt
- JWT token expiration and validation
- CORS configuration for frontend integration
- Input sanitisation and SQL injection prevention

**Business Logic:**
- Real-world emission factors from UK government data
- Activity-specific calculation algorithms
- Personal analytics and progress tracking
- Context-aware recommendation system