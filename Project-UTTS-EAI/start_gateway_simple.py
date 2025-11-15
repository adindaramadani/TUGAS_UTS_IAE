"""
Start API Gateway dengan versi sederhana untuk test
"""
import os
import sys

# Add parent directory
parent_dir = os.path.dirname(os.path.abspath('.'))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from config import SERVICES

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

# Simple health check - tidak check service lain
@app.route('/health', methods=['GET'])
def health():
    """Simple health check"""
    return jsonify({
        'status': 'healthy',
        'gateway': 'running',
        'message': 'API Gateway is running'
    }), 200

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
    return jsonify({'message': 'API Gateway', 'status': 'running'}), 200

if __name__ == '__main__':
    port = 5000
    
    print("=" * 60)
    print("API GATEWAY - SIMPLE VERSION")
    print("=" * 60)
    print(f"Starting on port {port}...")
    print(f"Running on: http://0.0.0.0:{port}")
    print(f"Health check: http://localhost:{port}/health")
    print("=" * 60)
    print()
    print("Press Ctrl+C to stop")
    print()
    
    try:
        app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False, threaded=True)
    except KeyboardInterrupt:
        print("\n\nAPI Gateway stopped.")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()

