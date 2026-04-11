from sqlalchemy import Column,Integer,String,Boolean,ForeignKey,Date,DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True,index=True)
    username=Column(String,unique=True,index=True)
    email=Column(String,unique=True,index=True)
    hashed_password=Column(String,nullable=False)
    created_on=Column(DateTime(timezone=True),server_default=func.now())
    is_active=Column(Boolean,default=True)
    sessions=relationship("Session",back_populates="user",cascade="all,delete")

class Session(Base):
    __tablename__="sessions"
    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,ForeignKey("users.id",ondelete="CASCADE"))
    title=Column(String,nullable=False)
    subject=Column(String,nullable=False)
    duration_min=Column(Integer,nullable=False)
    date=Column(Date,nullable=False)
    notes=Column(String,nullable=True)
    user=relationship("User",back_populates="sessions")