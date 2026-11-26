from sqlalchemy import create_engine,Column,Integer,VARCHAR,DATE,ForeignKey
from sqlalchemy.orm import declarative_base,relationship,sessionmaker,Session
from utilities import get_var
from typing import Annotated
from fastapi import Depends
db_url=get_var('DB_URL')
engine=create_engine(url=db_url)
Base=declarative_base()
Db_session=sessionmaker(bind=engine,autoflush=False,autocommit=False)

def get_db():
    db=Db_session()
    try:
        yield db
    finally:
        db.close()
db_depends=Annotated[Session,Depends(get_db)]
def make_db():
    Base.metadata.create_all(engine)

class BaseClass(Base):
    __allow_unmapped__=True
    __abstract__=True
    id=Column(Integer,primary_key=True,autoincrement=True)

class LongUrl(BaseClass):
    __tablename__='long_urls'
    url=Column(VARCHAR(2048),nullable=False)
    short=relationship('ShortUrl',uselist=False,back_populates='long')
    short_id=Column(ForeignKey('short_urls.id'),unique=True)

class ShortUrl(BaseClass):
    __tablename__='short_urls'
    url=Column(VARCHAR(7),nullable=False,unique=True)
    long=relationship('LongUrl',uselist=False,back_populates='short',cascade='all, delete-orphan')
    user_id=Column(ForeignKey('users.id'))
    user=relationship('User',uselist=False,back_populates='urls')

class User(BaseClass):
    __tablename__='users'
    username=Column(VARCHAR(32),unique=True,nullable=False)
    password=Column(VARCHAR(128),nullable=False)
    urls=relationship('ShortUrl',uselist=True,back_populates='user',cascade='all, delete-orphan') 
