from pydantic import BaseModel
from datetime import date as typedate, datetime
from typing import Optional

class CreateUser(BaseModel):
    username:str
    email:str
    password:str
class UserLogin(BaseModel):
    email:str
    password:str
class UserResponse(BaseModel):
    id:int
    username:str
    email:str
    created_on:datetime
    is_active:bool

    class Config:
        from_attributes=True

class CreateSession(BaseModel):
    title:str
    subject:str
    duration_min:int
    date:typedate
    notes: Optional[str]=None
class SessionUpdate(BaseModel):
    title:Optional[str]=None
    subject:Optional[str]=None
    duration_min:Optional[int]=None
    date:Optional[typedate]=None
    notes:Optional[str]=None
class SessionResponse(BaseModel):
    id:int
    title:str
    subject:str
    duration_min:int
    date:typedate
    notes:Optional[str]=None
    user_id:int

    class Config:
        from_attributes=True