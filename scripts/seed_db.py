import sys
import os
from datetime import date, timedelta
from sqlalchemy.orm import Session

# Add current directory to path to import app
sys.path.append(os.getcwd())

from app.db.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.transaction import Transaction
from app.services.auth import get_password_hash

def seed_data():
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Check if data already exists
    if db.query(User).first():
        print("Data already exists, skipping seed.")
        db.close()
        return

    print("Seeding database...")
    
    # 1. Create Users
    users = [
        User(username="admin", email="admin@zorvyn.com", hashed_password=get_password_hash("admin123"), role="admin"),
        User(username="analyst", email="analyst@zorvyn.com", hashed_password=get_password_hash("analyst123"), role="analyst"),
        User(username="sayam", email="sayam@zorvyn.com", hashed_password=get_password_hash("sayam123"), role="viewer"),
    ]
    db.add_all(users)
    db.commit()
    
    # Get user IDs
    admin_id = db.query(User).filter(User.username == "admin").first().id
    sayam_id = db.query(User).filter(User.username == "sayam").first().id
    
    # 2. Create Transactions for Sayam (Viewer)
    categories = ["Food", "Transport", "Rent", "Salary", "Entertainment"]
    today = date.today()
    
    transactions = [
        # Income
        Transaction(amount=5000, type="income", category="Salary", date=today - timedelta(days=5), description="March Salary", user_id=sayam_id),
        # Expenses
        Transaction(amount=1200, type="expense", category="Rent", date=today - timedelta(days=2), description="Monthly Rent", user_id=sayam_id),
        Transaction(amount=50, type="expense", category="Food", date=today - timedelta(days=1), description="Lunch", user_id=sayam_id),
        Transaction(amount=100, type="expense", category="Transport", date=today, description="Fuel", user_id=sayam_id),
    ]
    
    # Add some transactions for Admin too
    transactions.append(Transaction(amount=1000, type="income", category="Freelance", date=today, description="Project X", user_id=admin_id))
    
    db.add_all(transactions)
    db.commit()
    db.close()
    print("Database seeded successfully!")

if __name__ == "__main__":
    seed_data()
