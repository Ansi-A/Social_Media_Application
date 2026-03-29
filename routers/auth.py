from fastapi import FastAPI, Response,status,HTTPException,Depends, APIRouter 
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app import models,security,schemas,oauth2
from app.database import get_db




router= APIRouter(
    tags=["Authentication"]
)


@router.post("/login", status_code=status.HTTP_200_OK)
def login( user_credentials:OAuth2PasswordRequestForm=Depends(),db:Session = Depends(get_db)):
    user=db.query(models.Users).filter(models.Users.email == user_credentials.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")
    if not security.verify_password(user_credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")
    
    access_token= oauth2.create_access_token(data={"user_id": user.id })

    return {"access_token": access_token, "token_type": "bearer"}
      

    