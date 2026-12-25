
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Database URL
SQLALCHEMY_DATABASE_URL ='postgresql://postgres.nzocnenlyngqnyklveob:fastapitodoapp@aws-1-eu-west-1.pooler.supabase.com:5432/postgres'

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

# Create Base Class
Base = declarative_base()

