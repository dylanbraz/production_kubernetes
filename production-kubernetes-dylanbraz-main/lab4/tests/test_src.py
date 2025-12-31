
import pytest
from fastapi.testclient import TestClient
from src.housing_predict import sub_application_housing_predict
from datetime import datetime

client = TestClient(sub_application_housing_predict)

# Test endpoint
def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    returned_time = response.json()["time"]
    expected_time = datetime.now().isoformat()[:19]
    assert returned_time[:19] == expected_time

# Test endpoint with a valid name
def test_hello_endpoint_valid_input():
    response = client.get("/hello?name=John")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello John"}

# Test endpoint with invalid input (missing name)
def test_hello_endpoint_invalid_input():
    response = client.get("/hello")
    assert response.status_code == 422
    assert "detail" in response.json() 

# Test endpoint with valid input
def test_predict_valid_input():
    payload = {
        "MedInc": 8.3252,
        "HouseAge": 41.0,
        "AveRooms": 6.9841,
        "AveBedrms": 1.0238,
        "Population": 322.0,
        "AveOccup": 2.5556,
        "Latitude": 37.88,
        "Longitude": -122.23
    }
    response = client.post("/predict", json=payload)
    print(response.json())
    assert response.status_code == 200
    assert "prediction" in response.json()

# Test endpoint with missing features
def test_predict_missing_feature():
    payload = {
        "MedInc": 8.3252,
        "HouseAge": 41.0,
        "AveRooms": 6.9841,
        "AveBedrms": 1.0238,
        "Population": 322.0,
        "AveOccup": 2.5556
        # Missing Latitude and Longitude
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
    assert "detail" in response.json()

# Test endpoint with invalid latitude
def test_predict_invalid_latitude():
    payload = {
        "MedInc": 8.3252,
        "HouseAge": 41.0,
        "AveRooms": 6.9841,
        "AveBedrms": 1.0238,
        "Population": 322.0,
        "AveOccup": 2.5556,
        "Latitude": 100.0,
        "Longitude": -122.23
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
    assert "detail" in response.json() 

# Test endpoint with invalid longitude
def test_predict_invalid_longitude():
    payload = {
        "MedInc": 8.3252,
        "HouseAge": 41.0,
        "AveRooms": 6.9841,
        "AveBedrms": 1.0238,
        "Population": 322.0,
        "AveOccup": 2.5556,
        "Latitude": 37.88,
        "Longitude": -200.0
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
    assert "detail" in response.json()

def test_predict_bad_type():
    payload = {
        "MedInc": "invalid_string_instead_of_number",
        "HouseAge": 41.0,
        "AveRooms": 6.9841,
        "AveBedrms": 1.0238,
        "Population": 322.0,
        "AveOccup": 2.5556,
        "Latitude": 37.88,
        "Longitude": -122.23
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
    assert "detail" in response.json()

def test_predict_extra_feature():
    payload = {
        "MedInc": 8.3252,
        "HouseAge": 41.0,
        "AveRooms": 6.9841,
        "AveBedrms": 1.0238,
        "Population": 322.0,
        "AveOccup": 2.5556,
        "Latitude": 37.88,
        "Longitude": -122.23,
        "ExtraFeature": 123
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
    assert "detail" in response.json()

def test_predict_missing_and_extra_feature():
    payload = {
        "MedInc": 8.3252,
        "HouseAge": 41.0,
        "AveBedrms": 1.0238,
        "Population": 322.0,
        "Latitude": 37.88,
        "Longitude": -122.23,
        "ExtraFeature": 123  
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422 
    assert "detail" in response.json() 

def test_predict_bad_type_only_in_format():
    payload = {
        "MedInc": 8.3252,
        "HouseAge": 41.0,
        "AveRooms": 6.9841,
        "AveBedrms": "invalid_string_instead_of_number",
        "Population": 322.0,
        "AveOccup": 2.5556,
        "Latitude": 37.88,
        "Longitude": -122.23
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
    assert "detail" in response.json() 
