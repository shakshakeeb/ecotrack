from app.utils.carbon_calculator import calculate_carbon_footprint
from app.models.carbon import ActivityType, TransportMode

def test_transport_car_calculation():
    data = {
        "activity_type": ActivityType.TRANSPORT,
        "transport_mode": TransportMode.CAR,
        "distance_km": 25.5
    }
    result = calculate_carbon_footprint(data)
    assert result == 4.3605

def test_energy_calculation():
    data = {
        "activity_type": ActivityType.ENERGY,
        "energy_kwh": 100,
        "energy_source": "uk_grid"
    }
    result = calculate_carbon_footprint(data)
    assert result == 23.3

def test_food_calculation():
    data = {
        "activity_type": ActivityType.FOOD,  # average meal 0.5 kg CO2 per meal
        "food_category": "beef"
    }
    result = calculate_carbon_footprint(data)
    assert result == 13.5