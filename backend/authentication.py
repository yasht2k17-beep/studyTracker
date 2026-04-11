from passlib.context import CryptContext
from jose import JWTError,jwt
from datetime import datetime,timedelta,timezone
from fastapi import Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import SessionLocal
import models
import os
from dotenv import load_dotenv

load_dotenv()

pass_context=CryptContext(schemes=["bcrypt"],deprecated="auto")
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="login")

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_pass(password:str):
    return pass_context.hash(password)

def verify_pass(plain_pass:str,hashed_pass:str):
    return pass_context.verify(plain_pass,hashed_pass)

SECRET_KEY=os.getenv("SECRET_KEY")
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=60

def create_access_token(data:dict):
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)

def get_current_user(token:str=Depends(oauth2_scheme),db:Session=Depends(get_db)):
    cred_exception=HTTPException( status_code=status.HTTP_401_UNAUTHORIZED,detail="could not validate")
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        email:str=payload.get("sub")
    except JWTError:
        raise cred_exception
    user=db.query(models.User).filter(models.User.email==email).first()

    return user