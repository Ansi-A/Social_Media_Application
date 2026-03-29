from typing_extensions import Literal

from pydantic import BaseModel, EmailStr
from pydantic.types import conint
from datetime import datetime
from typing import Optional,Annotated


class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True
    
class PostCreate(PostBase):
    pass
    
class UserResponse(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime
    model_config = {"from_attributes": True}

class PostResponse(PostBase):
    id: int
    created_at: datetime
    owner_id: int
    owner:UserResponse
    model_config = {"from_attributes": True}


class PostOut(BaseModel):
    Post: PostResponse
    votes: int


class UserBase(BaseModel):
    email: EmailStr
    password: str

class UserCreate(UserBase):
    pass

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id:Optional[int] = None

class Vote(BaseModel):
    post_id: int
    
    dir: Literal[0, 1]
    

    
class VoteResponse(BaseModel):
    post_id: int
    user_id: int
   
    

