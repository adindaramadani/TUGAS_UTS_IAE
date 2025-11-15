"""
Payment Service - Mengelola payment processing
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os
import sys
import requests
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from config import Config, SERVICES

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = Config.get_db_url(Config.PAYMENT_DB_NAME)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app)
db = SQLAlchemy(app)

# Models
class Payment(db.Model):
    """Payment Model"""
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    course_id = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50), nullable=False)  # credit_card, bank_transfer, e_wallet
    status = db.Column(db.String(20), default='pending')  # pending, completed, failed, refunded
    transaction_id = db.Column(db.String(100), unique=True, nullable=True)
    payment_date = db.Column(db.DateTime, server_default=db.func.now())
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'course_id': self.course_id,
            'amount': self.amount,
            'payment_method': self.payment_method,
            'status': self.status,
            'transaction_id': self.transaction_id,
            'payment_date': self.payment_date.isoformat() if self.payment_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Helper functions
def get_course(course_id):
    """Get course from course service"""
    try:
        response = requests.get(f"{SERVICES['course']}/api/courses/{course_id}")
        if response.status_code == 200:
            return response.json().get('course')
        return None
    except:
        return None

def get_user(user_id):
    """Get user from user service"""
    try:
        response = requests.get(f"{SERVICES['user']}/api/users/{user_id}")
        if response.status_code == 200:
            return response.json().get('user')
        return None
    except:
        return None

def generate_transaction_id():
    """Generate unique transaction ID"""
    return f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}{os.urandom(4).hex().upper()}"

# Routes
@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'payment-service'}), 200

@app.route('/api/payments', methods=['POST'])
def create_payment():
    """Create new payment"""
    try:
        data = request.get_json()
        
        if not data or not data.get('user_id') or not data.get('course_id') or not data.get('amount'):
            return jsonify({'error': 'Missing required fields: user_id, course_id, and amount'}), 400
        
        user_id = data['user_id']
        course_id = data['course_id']
        amount = float(data['amount'])
        
        # Verify user exists
        user = get_user(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Verify course exists and get price
        course = get_course(course_id)
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        # Validate amount matches course price
        if amount != course.get('price', 0):
            return jsonify({'error': 'Payment amount does not match course price'}), 400
        
        payment = Payment(
            user_id=user_id,
            course_id=course_id,
            amount=amount,
            payment_method=data.get('payment_method', 'credit_card'),
            status='pending',
            transaction_id=generate_transaction_id()
        )
        
        db.session.add(payment)
        db.session.commit()
        
        # Simulate payment processing (in production, integrate with payment gateway)
        # Auto-complete payment for demo purposes
        payment.status = 'completed'
        payment.payment_date = datetime.now()
        db.session.commit()
        
        return jsonify({
            'message': 'Payment processed successfully',
            'payment': payment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/payments', methods=['GET'])
def get_payments():
    """Get all payments with optional filters"""
    try:
        user_id = request.args.get('user_id', type=int)
        course_id = request.args.get('course_id', type=int)
        status = request.args.get('status')
        
        query = Payment.query
        
        if user_id:
            query = query.filter_by(user_id=user_id)
        if course_id:
            query = query.filter_by(course_id=course_id)
        if status:
            query = query.filter_by(status=status)
        
        payments = query.all()
        
        # Enrich dengan data course dan user
        enriched_payments = []
        for payment in payments:
            payment_dict = payment.to_dict()
            course = get_course(payment.course_id)
            user = get_user(payment.user_id)
            payment_dict['course'] = course
            payment_dict['user'] = user
            enriched_payments.append(payment_dict)
        
        return jsonify({
            'payments': enriched_payments,
            'count': len(payments)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/payments/<int:payment_id>', methods=['GET'])
def get_payment(payment_id):
    """Get payment by ID"""
    try:
        payment = Payment.query.get_or_404(payment_id)
        payment_dict = payment.to_dict()
        
        # Enrich dengan data course dan user
        course = get_course(payment.course_id)
        user = get_user(payment.user_id)
        payment_dict['course'] = course
        payment_dict['user'] = user
        
        return jsonify({'payment': payment_dict}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/payments/<int:payment_id>/status', methods=['PUT'])
def update_payment_status(payment_id):
    """Update payment status"""
    try:
        payment = Payment.query.get_or_404(payment_id)
        data = request.get_json()
        
        if not data.get('status'):
            return jsonify({'error': 'Missing status field'}), 400
        
        payment.status = data['status']
        
        if data['status'] == 'completed' and not payment.payment_date:
            payment.payment_date = datetime.now()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Payment status updated successfully',
            'payment': payment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    port = int(os.getenv('PAYMENT_SERVICE_PORT', 5004))
    app.run(host='0.0.0.0', port=port, debug=True)

