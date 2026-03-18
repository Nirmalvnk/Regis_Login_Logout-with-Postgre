from fastapi import FastAPI
from .database import engine
from . import models
from .routes import user_routes

models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(user_routes.router)