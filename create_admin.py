from app import app
from extensions import db
from models.user import User
from getpass import getpass

def create_admin():
    print("\n===== CAMPUSCART ADMIN CREATION =====")

    username = input("Enter admin username: ").strip()
    email = input("Enter admin email: ").strip().lower()
    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not username or not email or not password:
        print("All fields are required.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    with app.app_context():

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            print("An account with this email already exists.")
            print("Use another email address.")
            return

        admin = User(
            username=username,
            email=email,
            role="admin"
        )

        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        print("\nAdmin account created successfully!")
        print("Username:", username)
        print("Email:", email)
        print("Role: admin")


if __name__ == "__main__":
    create_admin()