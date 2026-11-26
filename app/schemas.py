from pydantic import BaseModel,HttpUrl,Field

class UrlRequest(BaseModel):
    url:HttpUrl

class UrlResponse(BaseModel):
    id:int
    short:HttpUrl
    long:HttpUrl

class UserRequest(BaseModel):
    username:str=Field(min_length=2)
    password:str=Field(min_length=8)

class UserUpdate(BaseModel):
    username:str|None=None
    password:str|None=None

class UserResponse(BaseModel):
    username:str
    id:int
    urls:list[UrlResponse]

class Token(BaseModel):
    access_token:str
    token_type:str




