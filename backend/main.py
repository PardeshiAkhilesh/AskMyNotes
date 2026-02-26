from fastapi import FastAPI, HTTPException, status, Depends, APIRouter

from servies.register_reouter import router as auth_router
from servies.notes_router import router as notes_router
#from service.user_profile_routers import router as user_profile_router
from database.sql import Base, engine
from utils.auth_bearer import JWTBearer
from models.register import User
from sqlalchemy.orm import Session
from database.sql import get_db


app = FastAPI(title="Calorie Tracking API", description="API for user registration and authentication")

app.include_router(auth_router)
app.include_router(notes_router)
#app.include_router(user_profile_router)
Base.metadata.create_all(bind=engine)

@app.get('/getusers')
def getusers( dependencies=Depends(JWTBearer()),session: Session = Depends(get_db)):
    user = session.query(User).all()
    return user

@app.get("/")
def read_root():
    return {"message": "Welcome to the AskMySELF Tracking API!"}