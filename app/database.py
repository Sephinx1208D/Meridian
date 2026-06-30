from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings  # Import our central application settings

# 1. Create the Database Engine using our type-safe config
engine = create_engine(
    settings.DATABASE_URL,
    echo=True  # Prints raw SQL execution logs to your terminal
)

# 2. Create a Session Factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Create the Declarative Base Class for our models
Base = declarative_base()

# 4. Dependency injection helper function for routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()