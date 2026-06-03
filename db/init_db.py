# db/init_db.py
from db.session import engine, Base
from db import models  # అన్ని models import అవ్వాలి

def create_tables():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("Done! Tables created:")
    for table in Base.metadata.tables.keys():
        print(f"  ✓ {table}")

if __name__ == "__main__":
    create_tables()