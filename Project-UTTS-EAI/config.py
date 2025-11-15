"""
Configuration untuk semua services
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '3306')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
    
    # Database names
    USER_DB_NAME = os.getenv('USER_DB_NAME', 'user_service_db')
    COURSE_DB_NAME = os.getenv('COURSE_DB_NAME', 'course_service_db')
    ENROLLMENT_DB_NAME = os.getenv('ENROLLMENT_DB_NAME', 'enrollment_service_db')
    PAYMENT_DB_NAME = os.getenv('PAYMENT_DB_NAME', 'payment_service_db')
    
    @staticmethod
    def get_db_url(db_name):
        """Generate database URL"""
        password = f":{Config.DB_PASSWORD}" if Config.DB_PASSWORD else ""
        return f"mysql+pymysql://{Config.DB_USER}{password}@{Config.DB_HOST}:{Config.DB_PORT}/{db_name}"

# Service URLs
SERVICES = {
    'user': f"http://localhost:{os.getenv('USER_SERVICE_PORT', '5001')}",
    'course': f"http://localhost:{os.getenv('COURSE_SERVICE_PORT', '5002')}",
    'enrollment': f"http://localhost:{os.getenv('ENROLLMENT_SERVICE_PORT', '5003')}",
    'payment': f"http://localhost:{os.getenv('PAYMENT_SERVICE_PORT', '5004')}"
}

