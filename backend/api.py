from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.db import init_db, seed_demo_workouts
from backend.service import book_workout, list_workouts

BASE_DIR = Path(__file__).resolve().parent.parent
WEBAPP_INDEX = BASE_DIR / "webapp" / "index.html"


class BookingRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    workout_id: int = Field(..., gt=0)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_demo_workouts()
    yield


app = FastAPI(title="Fitness Booking API", lifespan=lifespan)


@app.get("/", include_in_schema=False)
@app.get("/app", include_in_schema=False)
def serve_webapp() -> FileResponse:
    return FileResponse(WEBAPP_INDEX)


@app.get("/api/workouts")
def get_workouts() -> list[dict]:
    return list_workouts()


@app.post("/api/bookings")
def create_booking(payload: BookingRequest) -> dict:
    ok, message = book_workout(user_id=payload.user_id, workout_id=payload.workout_id)
    if not ok:
        raise HTTPException(status_code=400, detail=message)
    return {"ok": True, "message": message}