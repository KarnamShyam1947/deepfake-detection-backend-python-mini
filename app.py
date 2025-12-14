from fastapi import FastAPI
from routes import user, auth, history
from models import Base
from config.db import engine
from utils import create_default_admin

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(history.router)

@app.on_event("startup")
async def startup_event():
    create_default_admin()

@app.get("/")
async def home():
    return {"Hello": "World"}