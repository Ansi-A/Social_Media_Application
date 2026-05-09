from fastapi import FastAPI, Response,status,HTTPException,Depends, APIRouter
from sqlalchemy.orm import Session
from app import models,schemas,security
from  app.database import get_db



router= APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/")
def get_users(db :Session = Depends(get_db)):
    users=db.query(models.Users).all()
    return users

@router.post("/",status_code=status.HTTP_201_CREATED,response_model=schemas.UserResponse)
def get_users(user:schemas.UserCreate ,db :Session = Depends(get_db)):
    hashed_password= security.hash_password(user.password)
    user.password= hashed_password
    new_user=models.Users(**user.model_dump())
    if db.query(models.Users).filter(models.Users.email==user.email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"User with email '{user.email}' already exists")

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get("/{id}",status_code=status.HTTP_200_OK,response_model=schemas.UserResponse)
def get_user_by_id(id:int,db :Session = Depends(get_db)):
    user=db.query(models.Users).filter(models.Users.id==id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"User with id '{id}' was not found")
    return user
