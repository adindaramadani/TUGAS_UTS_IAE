"""
API Gateway - Central entry point untuk semua services
"""
from flask import Flask, request, jsonify, redirect
from flask_cors import CORS
import requests
import os
import sys

# Add parent directory to path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

try:
    from config import SERVICES
except ImportError as e:
    print(f"[ERROR] Cannot import config: {e}")
    print(f"   Current directory: {os.getcwd()}")
    print(f"   Script location: {os.path.abspath(__file__)}")
    print(f"   Parent directory: {parent_dir}")
    print(f"   Python path: {sys.path}")
    print()
    print("   Solution:")
    print("   1. Ensure config.py exists in the root directory")
    print("   2. Check if you're running from the correct directory")
    sys.exit(1)

app = Flask(__name__)
CORS(app)

def forward_request(service_name, path, method='GET', data=None):
    """Forward request ke service tertentu"""
    try:
        service_url = SERVICES.get(service_name)
        if not service_url:
            return None, {'error': f'Service {service_name} not found'}, 404
        
        url = f"{service_url}{path}"
        
        if method == 'GET':
            response = requests.get(url, params=request.args, timeout=5)
        elif method == 'POST':
            response = requests.post(url, json=data or request.get_json(), timeout=5)
        elif method == 'PUT':
            response = requests.put(url, json=data or request.get_json(), timeout=5)
        elif method == 'DELETE':
            response = requests.delete(url, timeout=5)
        else:
            return None, {'error': 'Method not allowed'}, 405
        
        return response.status_code, response.json(), None
    except requests.exceptions.RequestException as e:
        return None, {'error': f'Service {service_name} unavailable: {str(e)}'}, 503
    except Exception as e:
        return None, {'error': str(e)}, 500

# Health Check
@app.route('/health', methods=['GET'])
def health():
    """Check health of API Gateway and all services"""
    try:
        services_status = {}
        for service_name, service_url in SERVICES.items():
            try:
                response = requests.get(f"{service_url}/health", timeout=1)
                services_status[service_name] = {
                    'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                    'url': service_url
                }
            except requests.exceptions.Timeout:
                services_status[service_name] = {
                    'status': 'timeout',
                    'url': service_url
                }
            except requests.exceptions.ConnectionError:
                services_status[service_name] = {
                    'status': 'unavailable',
                    'url': service_url
                }
            except Exception as e:
                services_status[service_name] = {
                    'status': 'error',
                    'url': service_url,
                    'error': str(e)
                }
        
        all_healthy = all(s['status'] == 'healthy' for s in services_status.values())
        
        return jsonify({
            'status': 'healthy' if all_healthy else 'degraded',
            'gateway': 'running',
            'services': services_status
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'gateway': 'error',
            'error': str(e)
        }), 500

# User Service Routes
@app.route('/api/users/register', methods=['POST'])
def register_user():
    status, data, error = forward_request('user', '/api/users/register', 'POST')
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

@app.route('/api/users/login', methods=['POST'])
def login_user():
    status, data, error = forward_request('user', '/api/users/login', 'POST')
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

@app.route('/api/users', methods=['GET'])
def get_users():
    status, data, error = forward_request('user', '/api/users', 'GET')
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    status, data, error = forward_request('user', f'/api/users/{user_id}', 'GET')
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    status, data, error = forward_request('user', f'/api/users/{user_id}', 'PUT')
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    status, data, error = forward_request('user', f'/api/users/{user_id}', 'DELETE')
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

# Course Service Routes
@app.route('/api/courses', methods=['GET', 'POST'])
def courses():
    if request.method == 'GET':
        status, data, error = forward_request('course', '/api/courses', 'GET')
    else:
        status, data, error = forward_request('course', '/api/courses', 'POST')
    
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

@app.route('/api/courses/<int:course_id>', methods=['GET', 'PUT', 'DELETE'])
def course(course_id):
    method = request.method
    status, data, error = forward_request('course', f'/api/courses/{course_id}', method)
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

# Enrollment Service Routes
@app.route('/api/enrollments', methods=['GET', 'POST'])
def enrollments():
    if request.method == 'GET':
        status, data, error = forward_request('enrollment', '/api/enrollments', 'GET')
    else:
        status, data, error = forward_request('enrollment', '/api/enrollments', 'POST')
    
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

@app.route('/api/enrollments/<int:enrollment_id>', methods=['GET', 'PUT', 'DELETE'])
def enrollment(enrollment_id):
    method = request.method
    status, data, error = forward_request('enrollment', f'/api/enrollments/{enrollment_id}', method)
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

# Payment Service Routes
@app.route('/api/payments', methods=['GET', 'POST'])
def payments():
    if request.method == 'GET':
        status, data, error = forward_request('payment', '/api/payments', 'GET')
    else:
        status, data, error = forward_request('payment', '/api/payments', 'POST')
    
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

@app.route('/api/payments/<int:payment_id>', methods=['GET'])
def payment(payment_id):
    status, data, error = forward_request('payment', f'/api/payments/{payment_id}', 'GET')
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

@app.route('/api/payments/<int:payment_id>/status', methods=['PUT'])
def update_payment_status(payment_id):
    status, data, error = forward_request('payment', f'/api/payments/{payment_id}/status', 'PUT')
    if error:
        return jsonify(error), status or 500
    return jsonify(data), status

# Root route
@app.route('/', methods=['GET'])
def index():
    return redirect('/index.html')

if __name__ == '__main__':
    port = int(os.getenv('API_GATEWAY_PORT', 5000))
    
    # Check if port is available
    import socket
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('localhost', port))
        sock.close()
        
        if result == 0:
            # Port is in use - check if it's actually our service
            try:
                test_response = requests.get(f"http://localhost:{port}/health", timeout=2)
                if test_response.status_code == 200:
                    print(f"[INFO] API Gateway sudah berjalan di port {port}!")
                    print(f"   Health: http://localhost:{port}/health")
                    sys.exit(0)
            except:
                pass
            
            print(f"[WARNING] Port {port} is already in use!")
            print(f"   Silakan kill process yang menggunakan port {port}")
            print(f"   Atau ubah port di file .env: API_GATEWAY_PORT=5005")
            print()
            print("   Untuk check process:")
            if os.name == 'nt':
                print(f"   netstat -ano | findstr :{port}")
                print(f"   Atau jalankan: python kill_port.py {port}")
            else:
                print(f"   lsof -i :{port}")
                print(f"   Atau jalankan: python kill_port.py {port}")
            print()
            sys.exit(1)
    except Exception as e:
        print(f"[WARNING] Warning checking port: {e}")
        print("   Lanjutkan start...")
    
    print("=" * 60)
    print("API GATEWAY")
    print("=" * 60)
    print(f"Starting on port {port}...")
    print(f"Running on: http://0.0.0.0:{port}")
    print(f"Health check: http://localhost:{port}/health")
    print("=" * 60)
    print()
    print("Initializing Flask app...")
    sys.stdout.flush()
    
    try:
        print("Starting Flask server...")
        sys.stdout.flush()
        app.run(  port=5000, debug=True, use_reloader=False, threaded=True)
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"[ERROR] Port {port} is already in use!")
            print()
            print("SOLUSI:")
            print("1. Kill process yang menggunakan port:")
            if os.name == 'nt':
                print(f"   python kill_port.py {port}")
                print(f"   Atau: netstat -ano | findstr :{port}")
                print(f"         taskkill /PID <PID> /F")
            else:
                print(f"   python kill_port.py {port}")
                print(f"   Atau: lsof -i :{port}")
                print(f"         kill <PID>")
            print()
            print("2. Atau ubah port di file .env:")
            print(f"   API_GATEWAY_PORT=5005")
            print("   (dan update frontend/app.js: API_BASE_URL)")
            print()
        else:
            print(f"[ERROR] {e}")
            print()
            print("Kemungkinan penyebab:")
            print("  - Port sudah digunakan")
            print("  - Permission denied")
            print("  - Firewall blocking")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nAPI Gateway dihentikan.")
        sys.exit(0)
    except Exception as e:
        print(f"[ERROR] {e}")
        print()
        print("Kemungkinan penyebab:")
        print("  - Import error (check dependencies)")
        print("  - Config error (check config.py dan .env)")
        print("  - Syntax error")
        import traceback
        traceback.print_exc()
        sys.exit(1)

