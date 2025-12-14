from fastapi import FastAPI
from sqlalchemy.orm import Session
from config.db import SessionLocal
from models import User
from config.security import hash_password

def create_default_admin():
    db: Session = SessionLocal()

    admin = db.query(User).filter(User.email == "admin@example.com").first()

    if not admin:
        admin_user = User(
            name="Admin",
            email="admin@example.com",
            password=hash_password("Admin@123"),
            role="admin",
        )
        db.add(admin_user)
        db.commit()
        print("Default admin user created.")
    else:
        print("Admin user already exists.")

    db.close()
