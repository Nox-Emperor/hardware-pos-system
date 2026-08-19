from database import master_engine, local_engine
from models import Base


def initialize_infrastructure():
    """Generates the physical SQL tables defined in models.py"""

    print("Initiating Master Ledger mapping sequence (PostgreSQL)...")
    try:
        # This command forces the engine to build tables if they do not exist
        Base.metadata.create_all(bind=master_engine)
        print("[SUCCESS] Master PostgreSQL tables generated successfully.")
    except Exception as e:
        print(f"[CRITICAL FAILURE] Master Database generation aborted: {e}")
        return

    print("Initiating Edge Ledger mapping sequence (SQLite)...")
    try:
        Base.metadata.create_all(bind=local_engine)
        print("[SUCCESS] Local SQLite edge node generated successfully.")
    except Exception as e:
        print(f"[CRITICAL FAILURE] Edge Database generation aborted: {e}")
        return


if __name__ == "__main__":
    initialize_infrastructure()