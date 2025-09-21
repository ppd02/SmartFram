from app import app, db
from models import User

def create_test_users():
    with app.app_context():
        # Check if users already exist
        admin_user = User.query.filter_by(username='admin').first()
        agronomist_user = User.query.filter_by(username='agronomist').first()
        farmer_user = User.query.filter_by(username='farmer').first()
        
        # Create admin user if not exists
        if not admin_user:
            admin = User(
                username='admin',
                email='admin@example.com',
                first_name='Admin',
                last_name='User',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("Admin user created")
        
        # Create agronomist user if not exists
        if not agronomist_user:
            agronomist = User(
                username='agronomist',
                email='agronomist@example.com',
                first_name='Agronomist',
                last_name='Expert',
                role='agronomist'
            )
            agronomist.set_password('agronomist123')
            db.session.add(agronomist)
            print("Agronomist user created")
        
        # Create farmer user if not exists
        if not farmer_user:
            farmer = User(
                username='farmer',
                email='farmer@example.com',
                first_name='Farmer',
                last_name='User',
                role='farmer'
            )
            farmer.set_password('farmer123')
            db.session.add(farmer)
            print("Farmer user created")
        
        db.session.commit()
        print("Test users created successfully")

if __name__ == "__main__":
    create_test_users()
