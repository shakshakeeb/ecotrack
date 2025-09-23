# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Planned
- React/Next.js frontend interface
- Data visualisation dashboards
- Social features and community challenges

## [1.0.0] - 2025-01-10

### Added
- User authentication system with JWT tokens
- User registration and login endpoints
- Secure password hashing with bcrypt
- Multi-category carbon footprint tracking (transport, energy, food)
- Automatic CO2 emission calculations using real-world factors
- Personal analytics and progress tracking against monthly targets
- Transport insights with personalised recommendations
- RESTful API with comprehensive OpenAPI documentation
- PostgreSQL database with proper relationships
- SQLAlchemy ORM models for users and carbon entries
- Pydantic schemas for request/response validation
- Environment-based configuration management
- CORS middleware for frontend integration
- Interactive API documentation with Swagger UI
- Real-time carbon calculation preview endpoint
- Database migration setup with Alembic

### Technical
- FastAPI framework with async support
- JWT-based stateless authentication
- Input validation and comprehensive error handling
- Emission factors based on UK government data
- Proper database indexing for performance
- Development server with auto-reload
- Docker-ready configuration

### Documentation
- Complete API reference with examples
- Technical architecture documentation
- Setup and installation guides
- Carbon calculation methodology
- Database schema documentation