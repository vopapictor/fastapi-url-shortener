from slowapi.util import get_remote_address
from slowapi import Limiter,_rate_limit_exceeded_handler
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv
import random
load_dotenv()
def get_var(key:str):
    return os.getenv(key)

limiter=Limiter(key_func=get_remote_address)
BASE62="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

def make_short_url():
    short=''
    for _ in range(7):
        short+=(random.choice(BASE62))
    return short
