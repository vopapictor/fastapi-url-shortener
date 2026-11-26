from fastapi import FastAPI,Request,HTTPException
from fastapi.responses import RedirectResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from routes import users,urls
from utilities import limiter
from contextlib import asynccontextmanager
from models import engine,ShortUrl,db_depends

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    engine.dispose()

app=FastAPI(lifespan=lifespan)
app.state.limiter=limiter
app.add_exception_handler(RateLimitExceeded,_rate_limit_exceeded_handler)
app.include_router(users.router,prefix="/api/users",tags=['users'])
app.include_router(urls.router,prefix='/api/urls',tags=['urls'])

@app.get("/short/{url}")
def redirect(url:str,db:db_depends,request:Request):
    short=db.query(ShortUrl).where(ShortUrl.url==url).first()
    if short:
        new=short.long.url
        return RedirectResponse(url=new,status_code=307)
    else:
        raise HTTPException(status_code=404,detail='Link not found')
