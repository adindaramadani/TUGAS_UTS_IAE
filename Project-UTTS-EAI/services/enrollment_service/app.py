"""
Enrollment Service - Mengelola student enrollment
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os
import sys
import requests

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from config import Config, SERVICES

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = Config.get_db_url(Config.ENROLLMENT_DB_NAME)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app)
db = SQLAlchemy(app)

# Models
class Enrollment(db.Model):
    """Enrollment Model"""
    __tablename__ = 'enrollments'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, nullable=False)
    course_id = db.Column(db.Integer, nullable=False)
    enrolled_at = db.Column(db.DateTime, server_default=db.func.now())
    status = db.Column(db.String(20), default='active')  # active, completed, cancelled
    progress = db.Column(db.Float, default=0.0)  # 0-100
    
    # Unique constraint untuk mencegah double enrollment
    __table_args__ = (db.UniqueConstraint('student_id', 'course_id', name='unique_enrollment'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'course_id': self.course_id,
            'enrolled_at': self.enrolled_at.isoformat() if self.enrolled_at else None,
            'status': self.status,
            'progress': self.progress
        }

# Helper function untuk komunikasi dengan service lain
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

# Routes
@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'enrollment-service'}), 200

@app.route('/api/enrollments', methods=['POST'])
def create_enrollment():
    """Create new enrollment"""
    try:
        data = request.get_json()
        
        if not data or not data.get('student_id') or not data.get('course_id'):
            return jsonify({'error': 'Missing required fields: student_id and course_id'}), 400
        
        student_id = data['student_id']
        course_id = data['course_id']
        
        # Verify user exists
        user = get_user(student_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Verify course exists
        course = get_course(course_id)
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        # Check if already enrolled
        existing = Enrollment.query.filter_by(
            student_id=student_id,
            course_id=course_id
        ).first()
        
        if existing:
            return jsonify({'error': 'Already enrolled in this course'}), 400
        
        enrollment = Enrollment(
            student_id=student_id,
            course_id=course_id,
            status=data.get('status', 'active'),
            progress=data.get('progress', 0.0)
        )
        
        db.session.add(enrollment)
        db.session.commit()
        
        return jsonify({
            'message': 'Enrolled successfully',
            'enrollment': enrollment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/enrollments', methods=['GET'])
def get_enrollments():
    """Get all enrollments with optional filters"""
    try:
        student_id = request.args.get('student_id', type=int)
        course_id = request.args.get('course_id', type=int)
        status = request.args.get('status')
        
        query = Enrollment.query
        
        if student_id:
            query = query.filter_by(student_id=student_id)
        if course_id:
            query = query.filter_by(course_id=course_id)
        if status:
            query = query.filter_by(status=status)
        
        enrollments = query.all()
        
        # Enrich dengan data course dan user
        enriched_enrollments = []
        for enrollment in enrollments:
            enrollment_dict = enrollment.to_dict()
            course = get_course(enrollment.course_id)
            user = get_user(enrollment.student_id)
            enrollment_dict['course'] = course
            enrollment_dict['student'] = user
            enriched_enrollments.append(enrollment_dict)
        
        return jsonify({
            'enrollments': enriched_enrollments,
            'count': len(enrollments)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/enrollments/<int:enrollment_id>', methods=['GET'])
def get_enrollment(enrollment_id):
    """Get enrollment by ID"""
    try:
        enrollment = Enrollment.query.get_or_404(enrollment_id)
        enrollment_dict = enrollment.to_dict()
        
        # Enrich dengan data course dan user
        course = get_course(enrollment.course_id)
        user = get_user(enrollment.student_id)
        enrollment_dict['course'] = course
        enrollment_dict['student'] = user
        
        return jsonify({'enrollment': enrollment_dict}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/enrollments/<int:enrollment_id>', methods=['PUT'])
def update_enrollment(enrollment_id):
    """Update enrollment"""
    try:
        enrollment = Enrollment.query.get_or_404(enrollment_id)
        data = request.get_json()
        
        if data.get('status'):
            enrollment.status = data['status']
        if data.get('progress') is not None:
            enrollment.progress = min(100.0, max(0.0, float(data['progress'])))
        
        db.session.commit()
        
        return jsonify({
            'message': 'Enrollment updated successfully',
            'enrollment': enrollment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/enrollments/<int:enrollment_id>', methods=['DELETE'])
def delete_enrollment(enrollment_id):
    """Delete enrollment (cancel enrollment)"""
    try:
        enrollment = Enrollment.query.get_or_404(enrollment_id)
        db.session.delete(enrollment)
        db.session.commit()
        
        return jsonify({'message': 'Enrollment cancelled successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    port = int(os.getenv('ENROLLMENT_SERVICE_PORT', 5003))
    app.run(host='0.0.0.0', port=port, debug=True)

