from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, conint

class PostBase(BaseModel):
    title: str
    content: str
    published: Optional[bool] = True

class PostCreate(PostBase):
    pass

class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        orm_mode = True  # This allows Pydantic to read data from SQLAlchemy models    

class Post(PostBase):
    id: int
    created_at: datetime
    owner_id: int
    owner : UserOut
    class Config:
        orm_mode = True  # This allows Pydantic to read data from SQLAlchemy models

class PostOut(BaseModel):
    Post: Post
    votes: int

    class Config:
        orm_mode = True  # This allows Pydantic to read data from SQLAlchemy models

class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str
    



class Token(BaseModel):
    access_token: str
    token_type: str 

class TokenData(BaseModel):
    id: Optional[int] = None

    class Config:
        orm_mode = True  # This allows Pydantic to read data from SQLAlchemy models    


class Vote(BaseModel):  
    post_id: int
    dir: conint(le=1)        # dir can be either 0 or 1
    
    class Config:
        orm_mode = True  # This allows Pydantic to read data from SQLAlchemy models