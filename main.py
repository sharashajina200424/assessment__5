from fastapi import FastAPI
from models.table_schema import Base
from database.db import engine
from routes import routes

Base.metadata.create_all(engine)
app = FastAPI()
app.include_router(routes.router)