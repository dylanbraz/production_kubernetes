from contextlib import AsyncExitStack
from datetime import datetime
from fastapi import FastAPI
from src.housing_predict import lifespan, sub_application_housing_predict

async def main_lifespan(app: FastAPI):
    async with AsyncExitStack() as stack:
        await stack.enter_async_context(
            lifespan(sub_application_housing_predict)
        )
        yield

app = FastAPI(lifespan=main_lifespan)
app.mount("/lab", sub_application_housing_predict)

@sub_application_housing_predict.get("/health")
async def health_check():
    return {"status": "healthy", "time": datetime.now().isoformat()}