from sqlalchemy import create_engine
from sqlalchemy.orm import  sessionmaker,declarative_base
from config.settings import DATABASE_URL

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

Base = declarative_base()