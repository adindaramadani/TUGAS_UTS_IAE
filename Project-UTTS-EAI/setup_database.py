"""
Script untuk setup database untuk semua services
"""
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', 3306))
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')

# Database names
DATABASES = [
    os.getenv('USER_DB_NAME', 'user_service_db'),
    os.getenv('COURSE_DB_NAME', 'course_service_db'),
    os.getenv('ENROLLMENT_DB_NAME', 'enrollment_service_db'),
    os.getenv('PAYMENT_DB_NAME', 'payment_service_db')
]

def create_databases():
    """Create all required databases"""
    try:
        # Connect to MySQL server (without specifying database)
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        print("=" * 50)
        print("SETUP DATABASE - EDUPLATFORM")
        print("=" * 50)
        
        for db_name in DATABASES:
            try:
                # Create database if not exists
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                print(f"✓ Database '{db_name}' berhasil dibuat/ditemukan")
            except Exception as e:
                print(f"✗ Error creating database '{db_name}': {str(e)}")
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print("=" * 50)
        print("Setup database selesai!")
        print("=" * 50)
        
    except Exception as e:
        print(f"✗ Error connecting to MySQL: {str(e)}")
        print("\nPastikan MySQL sudah berjalan dan konfigurasi di .env sudah benar.")
        return False
    
    return True

if __name__ == '__main__':
    create_databases()

