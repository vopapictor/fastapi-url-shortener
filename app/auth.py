from datetime import UTC,timedelta,datetime
import jwt
from fastapi import HTTPException,Depends
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from pwdlib import PasswordHash
from utilities import get_var
SECRET_KEY=get_var('SECRET_KEY')
ALGORITHM=get_var('ALGORITHM')
TOKEN_EXPIRE_MINUTES=int(get_var('TOKEN_EXPIRE_MINUTES'))

oauth2_scheme=OAuth2PasswordBearer(tokenUrl="api/users/login")

pass_hash=PasswordHash.recommended()
def hash_password(password:str):
    return pass_hash.hash(password)

def verify_password(password:str,hash:str):
    return pass_hash.verify(password,hash)

def create_acces_token(data:dict):
    token_dict=data.copy()
    expire=datetime.now(UTC)+timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    token_dict.update({'exp':expire})
    token=jwt.encode(token_dict,key=SECRET_KEY,algorithm=ALGORITHM)
    return token

def get_current_user(token:Annotated[str,Depends(oauth2_scheme)]):
    unauthenticated=HTTPException(status_code=401,detail="You are not authenticated")
    try:
        payload=jwt.decode(token,key=SECRET_KEY,algorithms=[ALGORITHM])
        user=payload.get('sub')
        if user is None:
            raise unauthenticated
    except jwt.InvalidTokenError:
        raise unauthenticated
    return user
user_depends=Annotated[str,Depends(get_current_user)]