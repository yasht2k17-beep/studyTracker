from fastapi import FastAPI,Depends,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from database import engine,Base,SessionLocal
import models
import schemas
from authentication import hash_pass,verify_pass,create_access_token,get_current_user

app=FastAPI()
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_methods=["*"],allow_headers=["*"],allow_credentials=True)

Base.metadata.create_all(bind=engine)

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/sessions/",response_model=schemas.SessionResponse)
def create_session(session:schemas.CreateSession,db=Depends(get_db),current_user:models.User=Depends(get_current_user)):
    new_session=models.Session(
        title=session.title,
        subject=session.subject,
        duration_min=session.duration_min,
        date=session.date,
        notes=session.notes,
        user_id=current_user.id,
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session

@app.get("/sessions/",response_model=list[schemas.SessionResponse])
def get_session(db=Depends(get_db),current_user:models.User=Depends(get_current_user)):
    return (db.query(models.Session).filter(models.Session.user_id==current_user.id).all())

@app.get("/sessions/{session_id}",response_model=schemas.SessionResponse)
def get_session(session_id:int,db=Depends(get_db),current_user:models.User=Depends(get_current_user)):
    session=db.query(models.Session).filter(models.Session.id==session_id,models.Session.user_id==current_user.id).first()

    if not session:
        raise HTTPException(status_code=404,detail="Session not found")    
    return session

@app.put("/sessions/{session_id}",response_model=schemas.SessionResponse)
def update_session(session_id:int,updated:schemas.CreateSession,db=Depends(get_db),current_user:models.User=Depends(get_current_user)):
    session=db.query(models.Session).filter(models.Session.id==session_id,models.Session.user_id==current_user.id).first()

    if not session:
        raise HTTPException(status_code=404,detail="Session not found")
    
    session.title=updated.title
    session.subject=updated.subject
    session.duration_min = updated.duration_min
    session.date = updated.date
    session.notes = updated.notes

    db.commit()
    db.refresh(session)
    return session
@app.delete("/sessions/{session_id}")
def delete_session(session_id:int,db=Depends(get_db),current_user:models.User=Depends(get_current_user)):
    session=db.query(models.Session).filter(models.Session.id==session_id,models.Session.user_id==current_user.id).first()

    if not session:
        raise HTTPException(status_code=404,detail="Session not found")
    
    db.delete(session)
    db.commit()

    return {"detail":"Session deleted successfully"}

@app.post("/register")
def register(user:schemas.CreateUser,db=Depends(get_db)):
    hashed=hash_pass(user.password)

    new_user=models.User(
        username=user.username,email=user.email,
        hashed_password=hashed,is_active=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"detail":"User registered successfully"}

@app.post("/login")
def login(form_data:OAuth2PasswordRequestForm=Depends(),db=Depends(get_db)):
    db_user=db.query(models.User).filter(models.User.email==form_data.username).first()

    if not db_user:
        raise HTTPException(status_code=401,detail="invalid credentials")
    if not verify_pass(form_data.password,db_user.hashed_password):
        raise HTTPException(status_code=400,detail="invalid credentials")
    
    token=create_access_token({"sub":db_user.email})
    return {"access_token":token,"token_type":"bearer"}