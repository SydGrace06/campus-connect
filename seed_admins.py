from getpass import getpass

from app import app
from extensions import db
from models import Account, UserRole
from routes.auth import pwd_hasher


def create_admin():
    print("--- Create Admin Account ---")

    username = input("Username: ").strip()
    email = input("Email: ").strip().lower()

    password = getpass("Password: ")
    confirm_password = getpass("Confirm password: ")

    # Basic validation
    if not username or not email:
        print("Username and email are required.")
        return

    if len(password) < 8:
        print("Password must be at least 8 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    # Check whether the account already exists
    existing_user = db.session.scalar(
        db.select(Account).filter_by(username=username)
    )

    existing_email = db.session.scalar(
        db.select(Account).filter_by(email=email)
    )

    if existing_user or existing_email:
        print("That username or email is already in use.")
        return

    # Create the admin account
    admin = Account(
        username=username,
        email=email,
        pwd_hasher=pwd_hasher.hash(password),
        user_role=UserRole.ADMIN
    )

    db.session.add(admin)
    db.session.commit()

    print(f"Admin account '{username}' successfully created.")


if __name__ == "__main__":
    with app.app_context():
        create_admin()