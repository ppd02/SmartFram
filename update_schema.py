from app import app, db
from models import User, FarmData, CropRecommendation, DiseaseDetection
import sqlite3

def update_crop_recommendation_table():
    """
    Update the crop_recommendation table to include the new columns
    and make the old ones nullable
    """
    print("Updating crop_recommendation table...")
    conn = sqlite3.connect('instance/smart_farming.db')
    cursor = conn.cursor()
    
    # For SQLite, we need to recreate the table to change NOT NULL constraints
    try:
        # Rename the current table
        cursor.execute('ALTER TABLE crop_recommendation RENAME TO crop_recommendation_old')
        print("Renamed existing table")
        
        # Create a new table with the correct schema (making original columns nullable)
        cursor.execute('''
        CREATE TABLE crop_recommendation (
            id INTEGER NOT NULL, 
            user_id INTEGER NOT NULL, 
            nitrogen FLOAT,
            phosphorus FLOAT,
            potassium FLOAT,
            temperature FLOAT NOT NULL, 
            humidity FLOAT,
            ph FLOAT NOT NULL, 
            rainfall FLOAT,
            recommended_crop VARCHAR(100), 
            date_created DATETIME,
            soil_type VARCHAR(50),
            moisture FLOAT,
            PRIMARY KEY (id), 
            FOREIGN KEY(user_id) REFERENCES user (id)
        )
        ''')
        print("Created new table with correct schema")
        
        # Copy data from the old table to the new one
        cursor.execute('''
        INSERT INTO crop_recommendation 
        SELECT id, user_id, nitrogen, phosphorus, potassium, temperature, humidity, ph, 
               rainfall, recommended_crop, date_created, soil_type, moisture
        FROM crop_recommendation_old
        ''')
        print("Copied data to new table")
        
        # Drop the old table
        cursor.execute('DROP TABLE crop_recommendation_old')
        print("Dropped old table")
        
    except sqlite3.OperationalError as e:
        print(f"Error updating table: {e}")
        conn.rollback()
        conn.close()
        raise e
    
    # Commit the changes
    conn.commit()
    conn.close()
    print("Schema update complete")

if __name__ == "__main__":
    with app.app_context():
        update_crop_recommendation_table()