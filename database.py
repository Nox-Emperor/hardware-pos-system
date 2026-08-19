import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 1. Inject Environment Variables into the runtime space
load_dotenv()

# 2. Extract Master Ledger Parameters (PostgreSQL)
DB_USER = os.getenv("DB_MASTER_USER")
DB_PASSWORD = os.getenv("DB_MASTER_PASSWORD")
DB_HOST = os.getenv("DB_MASTER_HOST")
DB_PORT = os.getenv("DB_MASTER_PORT")
DB_NAME = os.getenv("DB_MASTER_NAME")

# Construct the exact PostgreSQL dialect URI
MASTER_DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Extract Edge Node Parameters (SQLite)
LOCAL_DATABASE_URL = os.getenv("DB_LOCAL_PATH", "sqlite:///local_pos_edge.db")

# ==========================================
# 3. ENGINE INITIALIZATION (The Flux Controllers)
# ==========================================

# Master Engine: Includes connection pooling constraints to prevent database overload
# pool_size restricts concurrent connections, max_overflow allows temporary spikes
master_engine = create_engine(
    MASTER_DATABASE_URL,
    pool_size=10,
    max_overflow=20
)

# Local Engine: check_same_thread=False is required for SQLite in multithreaded GUI applications
local_engine = create_engine(
    LOCAL_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# ==========================================
# 4. SESSION FACTORIES (The State Managers)
# ==========================================

# These factories generate the active database sessions used to commit or rollback transactions
MasterSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=master_engine)
LocalSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=local_engine)

def get_master_db():
    """Generator function to yield a master database session and ensure strict closure."""
    db = MasterSessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_local_db():
    """Generator function to yield a local edge database session and ensure strict closure."""
    db = LocalSessionLocal()
    try:
        yield db
    finally:
        db.close()