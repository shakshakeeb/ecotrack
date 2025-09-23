# EcoTrack API Documentation
*Version 1.0.0*

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
All protected endpoints require a JWT token in the Authorisation header:
```
Authorisation: Bearer <jwt_token>
```

Get your token by logging in through `/auth/login`.

## Authentication Endpoints

### Register User
#### POST /auth/register
Create a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "testuser",
  "password": "securepassword",
  "full_name": "John Doe",
  "location": "London, UK",
  "monthly_carbon_target": 2.0
}
```

**Response (201):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "testuser",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2024-12-10T10:00:00Z",
  "monthly_carbon_target": 2.0,
  "location": "London, UK"
}
```

**Status Codes:**
- 201: User created successfully
- 400: User already exists or invalid data
- 422: Validation error

### Login User
#### POST /auth/login
Authenticate user and receive JWT token.

**Request (Form Data):**
```
username=testuser&password=securepassword
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Status Codes:**
- 200: Login successful
- 401: Invalid credentials
- 400: Inactive user

### Test Token
#### POST /auth/test-token
Verify JWT token validity.

**Headers:** `Authorisation: Bearer <token>`

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "testuser",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2024-12-10T10:00:00Z",
  "monthly_carbon_target": 2.0,
  "location": "London, UK"
}
```

## User Management Endpoints

### Get Current User Profile
#### GET /users/me
Retrieve authenticated user's profile information.

**Headers:** `Authorisation: Bearer <token>`

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "testuser",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2024-12-10T10:00:00Z",
  "monthly_carbon_target": 2.0,
  "location": "London, UK"
}
```

### Update User Profile
#### PUT /users/me
Update user profile information.

**Headers:** `Authorisation: Bearer <token>`

**Request Body:**
```json
{
  "full_name": "Updated Name",
  "location": "New City",
  "monthly_carbon_target": 1.5
}
```

**Response (200):** Updated user object

### Get User Carbon Statistics
#### GET /users/me/stats
Retrieve user's carbon footprint statistics and analytics.

**Headers:** `Authorisation: Bearer <token>`

**Response (200):**
```json
{
  "total_kg_co2": 87.76,
  "daily_average": 3.99,
  "monthly_total": 87.76,
  "target_progress": 4.4,
  "breakdown_by_category": {
    "transport": 4.36,
    "energy": 69.9,
    "food": 13.5
  },
  "monthly_target_kg": 2000,
  "recent_entries_count": 4,
  "days_tracked_this_month": 22
}
```

## Carbon Tracking Endpoints

### Create Carbon Entry
#### POST /carbon/entries
Record a new carbon footprint activity with automatic CO2 calculation.

**Headers:** `Authorisation: Bearer <token>`

**Transport Entry:**
```json
{
  "activity_type": "transport",
  "transport_mode": "car",
  "distance_km": 25.5,
  "description": "Drive to work"
}
```

**Energy Entry:**
```json
{
  "activity_type": "energy",
  "energy_kwh": 150,
  "energy_source": "uk_grid",
  "description": "Monthly electricity usage"
}
```

**Food Entry:**
```json
{
  "activity_type": "food",
  "food_category": "beef",
  "meal_type": "dinner",
  "description": "Steak dinner"
}
```

**Response (201):**
```json
{
  "id": 1,
  "user_id": 1,
  "activity_type": "transport",
  "transport_mode": "car",
  "distance_km": 25.5,
  "carbon_amount": 4.3605,
  "description": "Drive to work",
  "date_recorded": "2024-12-10T10:30:00Z",
  "energy_kwh": null,
  "energy_source": null,
  "meal_type": null,
  "food_category": null
}
```

### Get Carbon Entries
#### GET /carbon/entries
Retrieve user's carbon footprint entries with filtering and pagination.

**Headers:** `Authorisation: Bearer <token>`

**Parameters:**
- `skip`: Number of entries to skip (default: 0)
- `limit`: Number of entries to return (default: 100, max: 1000)
- `activity_type`: Filter by activity type (transport, energy, food)
- `days`: Number of days to look back (1-365)

**Example:** `GET /carbon/entries?limit=50&activity_type=transport&days=30`

**Response (200):**
```json
[
  {
    "id": 1,
    "user_id": 1,
    "activity_type": "transport",
    "carbon_amount": 4.36,
    "date_recorded": "2024-12-10T10:30:00Z",
    "transport_mode": "car",
    "distance_km": 25.5,
    "description": "Drive to work"
  }
]
```

### Get Specific Carbon Entry
#### GET /carbon/entries/{entry_id}
Retrieve a specific carbon entry by ID.

**Headers:** `Authorisation: Bearer <token>`

**Response (200):** Carbon entry object
**Status Codes:**
- 200: Entry found
- 404: Entry not found

### Delete Carbon Entry
#### DELETE /carbon/entries/{entry_id}
Delete a specific carbon entry.

**Headers:** `Authorisation: Bearer <token>`

**Response (200):**
```json
{
  "message": "Carbon entry deleted successfully"
}
```

### Calculate Carbon Emissions (Preview)
#### GET /carbon/calculate
Calculate CO2 emissions without saving to database.

**Parameters:**
- `activity_type`: Type of activity (transport, energy, food)
- `transport_mode`: Mode of transport (if activity_type=transport)
- `distance_km`: Distance traveled (if activity_type=transport)
- `energy_kwh`: Energy consumption (if activity_type=energy)
- `energy_source`: Energy source (if activity_type=energy)
- `food_category`: Food category (if activity_type=food)

**Example:** `GET /carbon/calculate?activity_type=transport&transport_mode=car&distance_km=50`

**Response (200):**
```json
{
  "activity_type": "transport",
  "calculated_emissions_kg": 8.55,
  "calculation_inputs": {
    "activity_type": "transport",
    "transport_mode": "car",
    "distance_km": 50
  }
}
```

### Get Transport Insights
#### GET /carbon/insights/transport
Analyse transport activities and provide recommendations.

**Headers:** `Authorisation: Bearer <token>`

**Parameters:**
- `days`: Number of days to analyse (default: 30, range: 1-365)

**Response (200):**
```json
{
  "period_days": 30,
  "total_transport_emissions_kg": 4.36,
  "total_distance_km": 25.5,
  "transport_breakdown": [
    {
      "transport_mode": "car",
      "total_emissions_kg": 4.36,
      "total_distance_km": 25.5,
      "trip_count": 1,
      "avg_emissions_per_km": 0.171,
      "avg_distance_per_trip": 25.5
    }
  ],
  "recommendations": [
    "Your transport emissions look good! Keep making conscious travel choices."
  ]
}
```

## Data Models

### Activity Types
- `transport`: Vehicle-based travel
- `energy`: Electricity and heating consumption
- `food`: Meal and food consumption
- `waste`: Waste generation (future)
- `shopping`: Consumer goods (future)

### Transport Modes
- `car`: Personal vehicle (0.171 kg CO2/km)
- `bus`: Public bus (0.089 kg CO2/km)
- `train`: Electric train (0.041 kg CO2/km)
- `flight`: Aircraft (0.255 kg CO2/km)
- `bike`: Bicycle (0 kg CO2/km)
- `walk`: Walking (0 kg CO2/km)

### Energy Sources
- `uk_grid`: UK electricity grid average (0.233 kg CO2/kWh)
- `solar`: Solar panels (0.045 kg CO2/kWh)
- `wind`: Wind turbines (0.011 kg CO2/kWh)

### Food Categories
- `beef`: Beef products (27.0 kg CO2/kg)
- `lamb`: Lamb products (39.0 kg CO2/kg)
- `pork`: Pork products (12.1 kg CO2/kg)
- `chicken`: Chicken products (6.9 kg CO2/kg)
- `fish`: Fish products (6.1 kg CO2/kg)
- `vegetarian`: Plant-based meals (2.0 kg CO2/kg)
- `vegan`: Vegan meals (1.5 kg CO2/kg)

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Error description"
}
```

### 401 Unauthorised
```json
{
  "detail": "Could not validate credentials"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "field_name"],
      "msg": "field required",
      "type": "missing"
    }
  ]
}
```

## Rate Limits
Currently no rate limits are implemented. In production, consider implementing rate limiting to prevent abuse.

## Changelog
### v1.0.0 (2024-12-10)
- Initial API release
- User authentication with JWT
- Carbon tracking for transport, energy, and food
- Automatic CO2 calculations
- Personal analytics and insights
- Transport recommendations system