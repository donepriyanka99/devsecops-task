from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import Base, Data
from app.schemas import DataCreate
from app.auth import verify_api_key
from prometheus_fastapi_instrumentator import Instrumentator
from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import Request
import signal
import asyncio

Base.metadata.create_all(bind=engine)

app = FastAPI()

Instrumentator().instrument(app).expose(app)

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

shutdown_event = asyncio.Event()

def signal_handler(*args):
    shutdown_event.set()

signal.signal(signal.SIGTERM, signal_handler)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/data")
@limiter.limit("5/minute")
def create_data(
    request: Request,
    data: DataCreate,
    db: Session = Depends(get_db),
    auth: str = Depends(verify_api_key)
):
    new_data = Data(
        user_id=data.user_id,
        payload=data.payload
    )

    db.add(new_data)
    db.commit()
    db.refresh(new_data)

    return {"id": new_data.id}

@app.get("/data/{id}")
def get_data(
    id: int,
    db: Session = Depends(get_db),
    auth: str = Depends(verify_api_key)
):
    data = db.query(Data).filter(Data.id == id).first()

    return {
        "id": data.id,
        "user_id": data.user_id,
        "payload": data.payload
    }
 
