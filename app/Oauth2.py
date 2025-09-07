from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from fastapi import HTTPException, status, Depends
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from .config import settings

from app import schemas

#secret key for signing JWT tokens
#Algorithm used for signing
#Expiration time for the token in seconds
OAuth2_schema = OAuth2PasswordBearer(tokenUrl="login")

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

def create_access_token(data: dict):
    """
    Create a JWT access token with the given data.
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": jwt.datetime.utcnow() + jwt.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_access_token(token: str,crredentials_exception):
    """
    Verify the JWT access token and return the decoded data.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id: str = payload.get("user_id")
        if id is None:  
            raise crredentials_exception
        toked_data = schemas.TokenData(id=id)
        
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        ) 
    return toked_data      
    
def get_current_user(token: str = Depends(OAuth2_schema), db : Session = Depends(get_db)):
    """
    Get the current user from the JWT access token.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    # Verify the access token and get the user data
    token_data = verify_access_token(token, credentials_exception)
    # Fetch the user from the database using the user ID from the token data
    user = db.query(models.User).filter(models.User.id == token_data.id).first()
    if user is None:
        raise credentials_exception
    return user    