import os
basedir = os.path.abspath(os.path.dirname(__file__))
from dotenv import load_dotenv
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'SECRET_KEY'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URI') or 'sqlite:///' + os.path.join(basedir, 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    HOST=os.getenv("HOST","127.0.0.1")
    PORT=os.getenv("POST",5000)
    DEBUG_MODE=os.getenv("DEBUG_MODE",True)