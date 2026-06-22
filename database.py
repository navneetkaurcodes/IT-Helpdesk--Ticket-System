from sqlalchemy import create_engine
#create_engine responsible to create connection between python and database

from sqlalchemy.ext.declarative import declarative_base
#declarative_base helps to create database tables

from sqlalchemy.orm import sessionmaker
# sessionmaker is used to create sessions that helps to perform CRUD operations

from dotenv import load_dotenv
import os

load_dotenv()
# loads variables from a local .env file (never committed to GitHub)

DATABASE_URL = os.getenv("DATABASE_URL")
# connection string read from environment instead of being hardcoded,
# so real credentials never end up in source control

if DATABASE_URL is None:
    raise RuntimeError(
        "DATABASE_URL is not set. Create a .env file (see .env.example) "
        "before running the app."
    )

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind = engine)

Base = declarative_base()

# Dependency Injection function

def get_db():

    db = SessionLocal()
    # creates database session
    
    try:
        yield db
        # temporarily gives session to API

    finally:

        db.close()
        # closes session after API closes    