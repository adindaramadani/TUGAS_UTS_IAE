"""
Script untuk menjalankan semua services secara bersamaan
"""
import subprocess
import sys
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

# Service configurations
SERVICES = [
    {
        'name': 'User Service',
        'path': 'services/user_service/app.py',
        'port': os.getenv('USER_SERVICE_PORT', '5001')
    },
    {
        'name': 'Course Service',
        'path': 'services/course_service/app.py',
        'port': os.getenv('COURSE_SERVICE_PORT', '5002')
    },
    {
        'name': 'Enrollment Service',
        'path': 'services/enrollment_service/app.py',
        'port': os.getenv('ENROLLMENT_SERVICE_PORT', '5003')
    },
    {
        'name': 'Payment Service',
        'path': 'services/payment_service/app.py',
        'port': os.getenv('PAYMENT_SERVICE_PORT', '5004')
    },
    {
        'name': 'API Gateway',
        'path': 'api_gateway/app.py',
        'port': os.getenv('API_GATEWAY_PORT', '5000')
    }
]

def check_service_ready(port, max_retries=10):
    """Check if service is ready by checking health endpoint"""
    for i in range(max_retries):
        try:
            response = requests.get(f"http://localhost:{port}/health", timeout=2)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(0.5)
    return False

def run_service(service):
    """Run a single service"""
    print(f"🚀 Starting {service['name']} on port {service['port']}...")
    try:
        # Run service without redirecting output so we can see errors
        if os.name == 'nt':  # Windows
            process = subprocess.Popen(
                [sys.executable, service['path']],
                creationflags=subprocess.CREATE_NEW_CONSOLE if hasattr(subprocess, 'CREATE_NEW_CONSOLE') else 0
            )
        else:  # Linux/Mac
            process = subprocess.Popen(
                [sys.executable, service['path']],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE
            )
        
        # Wait a bit and check if service is ready
        time.sleep(2)
        if check_service_ready(int(service['port'])):
            print(f"   ✓ {service['name']} is ready!")
            return process
        else:
            print(f"   ⚠ {service['name']} started but not responding yet (may still be initializing)")
            return process
    except Exception as e:
        print(f"   ✗ Error starting {service['name']}: {str(e)}")
        return None

def main():
    """Main function to run all services"""
    print("=" * 60)
    print("EDUPLATFORM - MICROSERVICE ARCHITECTURE")
    print("=" * 60)
    print("\nMemulai semua services...\n")
    
    processes = []
    
    # Start all services
    for service in SERVICES:
        process = run_service(service)
        if process:
            processes.append({
                'name': service['name'],
                'process': process,
                'port': service['port']
            })
        else:
            print(f"   ⚠ WARNING: {service['name']} gagal dimulai!")
        time.sleep(1)  # Small delay between services
    
    print("\n" + "=" * 60)
    print("Semua services telah dimulai!")
    print("=" * 60)
    
    # Verify services are actually running
    print("\nVerifying services...")
    time.sleep(3)  # Give services more time to start
    
    for proc in processes:
        port = int(proc['port'])
        if check_service_ready(port, max_retries=3):
            print(f"  ✓ {proc['name']} - http://localhost:{port} [READY]")
        else:
            print(f"  ⚠ {proc['name']} - http://localhost:{port} [NOT RESPONDING]")
            print(f"     Check terminal/log untuk error detail")
    
    print("\n" + "=" * 60)
    print("API Gateway: http://localhost:5000")
    print("Frontend: Buka file frontend/index.html di browser")
    print("=" * 60)
    print("\n⚠ PENTING: Jika ada service yang NOT RESPONDING:")
    print("   1. Check apakah ada error di terminal")
    print("   2. Pastikan database sudah dibuat (python setup_database.py)")
    print("   3. Pastikan MySQL sudah running")
    print("   4. Check file .env untuk konfigurasi database")
    print("\nTekan Ctrl+C untuk menghentikan semua services\n")
    
    try:
        # Wait for all processes
        for proc in processes:
            proc['process'].wait()
    except KeyboardInterrupt:
        print("\n\nMenghentikan semua services...")
        for proc in processes:
            try:
                proc['process'].terminate()
                proc['process'].wait(timeout=5)
            except:
                proc['process'].kill()
        print("Semua services telah dihentikan.")
        sys.exit(0)

if __name__ == '__main__':
    main()

