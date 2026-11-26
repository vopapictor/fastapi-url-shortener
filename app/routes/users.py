from fastapi import APIRouter,HTTPException,Request,Depends
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from auth import create_acces_token,get_current_user,user_depends,hash_password,verify_password
from models import User,db_depends
from schemas import UserRequest,UserResponse,UserUpdate,Token
from utilities import limiter
from sqlalchemy import update
router=APIRouter()

@router.post('/login')
@limiter.limit("5/minute")
def login(form_data:Annotated[OAuth2PasswordRequestForm,Depends()],db:db_depends,request:Request):
    user=db.query(User).where(User.username==form_data.username).first()
    if not user or not verify_password(form_data.password,user.password):
        raise HTTPException(status_code=400,detail="Wrong username or password")
    access_token=create_acces_token({'sub':str(user.id)})
    return Token(access_token=access_token,token_type='bearer')

@router.post('/signup')
@limiter.limit("5/minute")
def signup(user:UserRequest,db:db_depends,request:Request):
    username=user.username.strip()
    password=user.password.strip()
    if db.query(User).where(User.username==username).first():
        raise HTTPException(status_code=400,detail="Username already in use")
    db_password=hash_password(password)
    new_user=User(username=username,password=db_password)
    db.add(new_user)
    db.commit()
    return UserResponse(username=new_user.username,id=new_user.id,urls=new_user.urls)

@router.patch('/{user_id}')
def update_user(user_id:int,update_request:UserUpdate,user:user_depends,db:db_depends,request:Request):
    if user_id != int(user):
        raise HTTPException(status_code=403,detail="You are not authorized")
    if update_request.username:
        if db.query(User).where(User.username==update_request.username).first():
                raise HTTPException(status_code=400,detail="Username already in use")
        db.execute(update(User).where(User.id==user_id).values(username=update_request.username))
    if update_request.password:
        db.execute(update(User).where(User.id==user_id).values(password=hash_password(update_request.password)))
    db.commit()
    
@router.delete('/{user_id}')
def delete_user(user_id:int,user:user_depends,db:db_depends):
    if user_id !=int(user):
        raise HTTPException(status_code=403,detail="You are not authorized")
    deleted_user=db.query(User).where(User.id==user_id).first()
    db.delete(deleted_user)
    db.commit()