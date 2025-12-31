from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import List
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache
from joblib import load
from redis import asyncio as aioredis
import numpy as np
from datetime import datetime
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LAB3_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))
MODEL_PATH = os.path.join(LAB3_DIR, "model_pipeline.pkl")
model = load(MODEL_PATH)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

@asynccontextmanager
async def lifespan(app):
    # Initialize Redis connection
    redis = aioredis.from_url(REDIS_URL, encoding="utf8", decode_responses=True)
    try:
        await redis.ping()
        print("Redis connection successful")
    except Exception as e:
        print(f"Redis connection failed: {e}")

    # Initialize FastAPICache
    FastAPICache.init(RedisBackend(redis), prefix="w255-cache-prediction")
    print("FastAPICache initialized")
    print("FastAPICache initialized with Redis URL:", REDIS_URL)

    yield


class HousingInput(BaseModel):
    MedInc: float = Field(..., alias="MedInc")
    HouseAge: float = Field(..., alias="HouseAge")
    AveRooms: float = Field(..., alias="AveRooms")
    AveBedrms: float = Field(..., alias="AveBedrms")
    Population: float = Field(..., alias="Population")
    AveOccup: float = Field(..., alias="AveOccup")
    Latitude: float = Field(..., alias="Latitude")
    Longitude: float = Field(..., alias="Longitude")
    
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True
    )

    @classmethod
    def get_data(cls, items: List['HousingInput']) -> np.ndarray:
        return np.array([[item.MedInc, item.HouseAge, item.AveRooms, item.AveBedrms,
                          item.Population, item.AveOccup, item.Latitude, item.Longitude] 
                         for item in items])
    
    # Validate Latitude
    @field_validator('Latitude')
    def validate_latitude(cls, v):
        if not -90 <= v <= 90:
            raise ValueError("Invalid value for Latitude")
        return v

    # Validate Longitude
    @field_validator('Longitude')
    def validate_longitude(cls, v):
        if not -180 <= v <= 180:
            raise ValueError("Invalid value for Longitude")
        return v    

class HousingListInput(BaseModel):
    houses: List[HousingInput]

class HousingOutput(BaseModel):
    prediction: float

class HousingBulkOutput(BaseModel):
    predictions: List[float]

sub_application_housing_predict = FastAPI(lifespan=lifespan)

async def multi_predict(input_data: List[HousingInput]) -> List[float]:
    data_array = HousingInput.get_data(input_data)
    predictions = model.predict(data_array).tolist()
    return predictions

# Prediction endpoints
@sub_application_housing_predict.get("/test-redis")
async def test_redis():
    redis = aioredis.from_url(REDIS_URL, encoding="utf8", decode_responses=True)
    await redis.set("test_key", "test_value", ex=60)
    value = await redis.get("test_key")
    return {"test_key": value}

@sub_application_housing_predict.post("/predict", response_model=HousingOutput)
@cache(expire=600)
async def predict(req: Request, housing_input: HousingInput) -> HousingOutput:
    print(f"Cache key prefix: {FastAPICache.get_prefix()}")  # Logs the cache prefix
    input_data = np.array([[housing_input.MedInc, housing_input.HouseAge, housing_input.AveRooms,
                            housing_input.AveBedrms, housing_input.Population, housing_input.AveOccup,
                            housing_input.Latitude, housing_input.Longitude]])
    prediction_value = float(model.predict(input_data)[0])
    print("Received request for prediction")
    print("Prediction:", prediction_value)
    return {"prediction": prediction_value}

@sub_application_housing_predict.post("/bulk-predict", response_model=HousingBulkOutput)
@cache(expire=600)
async def bulk_predict(req: Request, housing_input: HousingListInput) -> HousingBulkOutput:
    predictions = await multi_predict(housing_input.houses)
    return {"predictions": predictions}

@sub_application_housing_predict.get("/health")
async def health_check():
    return {"status": "healthy", "time": datetime.now().isoformat()}

@sub_application_housing_predict.get("/hello")
async def hello_endpoint(name: str):
    return {"message": f"Hello {name}"}