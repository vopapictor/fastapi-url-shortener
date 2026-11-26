from fastapi import APIRouter,HTTPException,Request
from fastapi.responses import RedirectResponse
from utilities import limiter,make_short_url
from models import LongUrl,ShortUrl,User,db_depends
from schemas import UrlRequest
from auth import user_depends
from sqlalchemy.exc import IntegrityError

router = APIRouter()
@router.post('')
@limiter.limit("5/minute")
def create_url(user:user_depends,body:UrlRequest,db:db_depends,request:Request):
    id=int(user)
    url=str(body.url)
    if len(url)>2048:
        raise HTTPException(status_code=422,detail='The url is too long')
    created=False
    for _ in range(3):
        try:
            long=LongUrl(url=url)
            db.add(long)
            new_url=make_short_url()
            short=ShortUrl(url=new_url,user_id=id)
            long.short=short
            db.flush()
        except IntegrityError:
            db.rollback()
        else:
            created=True
            break
    if created:
        db.commit()
        return {'short_url':short.url}
    raise HTTPException(status_code=500,detail="Something went wrong when generating the url.")

@router.delete('/{url_id}')
def delete_url(user:user_depends,db:db_depends,url_id:int):
    id=int(user)
    short=db.query(ShortUrl).where(ShortUrl.id==url_id).first()
    if not short:
        raise HTTPException(status_code=404,detail="Doesn't exist")
    if short.user_id != id:
        raise HTTPException(status_code=403,detail="You are no authorized to delete this url!")
    db.delete(short)
    db.commit()

@router.get('/all')
def get_all(user:user_depends,db:db_depends,request:Request):
    query=db.query(User).where(User.id==int(user)).first()
    if query is None:
        raise HTTPException(status_code=400,detail="This user doesn't exist anymore")
    return query.urls


