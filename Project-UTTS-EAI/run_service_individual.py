"""
Script untuk menjalankan service secara individual (untuk debugging)
Usage: python run_service_individual.py <service_name>
Service names: user, course, enrollment, payment, gateway
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

SERVICE_MAP = {
    'user': {
        'name': 'User Service',
        'path': 'services/user_service/app.py',
        'port': os.getenv('USER_SERVICE_PORT', '5001')
    },
    'course': {
        'name': 'Course Service',
        'path': 'services/course_service/app.py',
        'port': os.getenv('COURSE_SERVICE_PORT', '5002')
    },
    'enrollment': {
        'name': 'Enrollment Service',
        'path': 'services/enrollment_service/app.py',
        'port': os.getenv('ENROLLMENT_SERVICE_PORT', '5003')
    },
    'payment': {
        'name': 'Payment Service',
        'path': 'services/payment_service/app.py',
        'port': os.getenv('PAYMENT_SERVICE_PORT', '5004')
    },
    'gateway': {
        'name': 'API Gateway',
        'path': 'api_gateway/app.py',
        'port': os.getenv('API_GATEWAY_PORT', '5000')
    }
}

def main():
    if len(sys.argv) < 2:
        print("Usage: python run_service_individual.py <service_name>")
        print("\nAvailable services:")
        for key, service in SERVICE_MAP.items():
            print(f"  {key:12} - {service['name']} (port {service['port']})")
        sys.exit(1)
    
    service_key = sys.argv[1].lower()
    
    if service_key not in SERVICE_MAP:
        print(f"Error: Service '{service_key}' tidak ditemukan")
        print("\nAvailable services:", ', '.join(SERVICE_MAP.keys()))
        sys.exit(1)
    
    service = SERVICE_MAP[service_key]
    
    print("=" * 60)
    print(f"Running {service['name']}")
    print("=" * 60)
    print(f"Port: {service['port']}")
    print(f"Path: {service['path']}")
    print("=" * 60)
    print("\nTekan Ctrl+C untuk menghentikan\n")
    
    # Import and run the service
    service_path = service['path']
    if os.path.exists(service_path):
        exec(open(service_path).read())
    else:
        print(f"Error: File {service_path} tidak ditemukan")
        sys.exit(1)

if __name__ == '__main__':
    main()

