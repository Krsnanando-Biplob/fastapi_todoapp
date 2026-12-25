
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base


# Database URL
SQLALCHEMY_DATABASE_URL ='postgresql://postgres.nzxearduimlelcxczruu:fastapiitodoapps@aws-1-ap-southeast-1.pooler.supabase.com:5432/postgres'

# Create Engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL
)

# Create Session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
