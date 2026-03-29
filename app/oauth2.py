from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session
from . import schemas,models
from . config import settings
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends,status,HTTPException
from app import database


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

SECRET_KEY =settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES

def create_access_token(data: dict):
    to_encode =data.copy()
    expire_time = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire_time})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_access_token(token:str,credentials_exception):
    try:
        payload =jwt.decode(token,SECRET_KEY, algorithms=[ALGORITHM])
        user_id:str=payload.get("user_id")
        if user_id is None:
            raise credentials_exception
        token_data =schemas.TokenData(user_id=user_id)
    except JWTError:
        raise credentials_exception
    return token_data

def current_user(token:str=Depends(oauth2_scheme),db:Session=Depends(database.get_db)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials", 
    headers={"WWW-Authenticate": "Bearer"})
    token= verify_access_token(token,credentials_exception)
    user = db.query(models.Users).filter(models.Users.id == token.user_id).first()
    if user is None:
        raise credentials_exception
    return user

