"""
Course Service - Mengelola course management
""" 
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from config import Config

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = Config.get_db_url(Config.COURSE_DB_NAME)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app)
db = SQLAlchemy(app)

# Models
class Course(db.Model):
    """Course Model"""
    __tablename__ = 'courses'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    instructor_id = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, default=0.0)
    category = db.Column(db.String(100), nullable=True)
    level = db.Column(db.String(50), default='beginner')  # beginner, intermediate, advanced
    duration_hours = db.Column(db.Integer, default=0)
    image_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'instructor_id': self.instructor_id,
            'price': self.price,
            'category': self.category,
            'level': self.level,
            'duration_hours': self.duration_hours,
            'image_url': self.image_url,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

# Routes
@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'course-service'}), 200

@app.route('/api/courses', methods=['POST'])
def create_course():
    """Create new course"""
    try:
        data = request.get_json()
        
        if not data or not data.get('title') or not data.get('instructor_id'):
            return jsonify({'error': 'Missing required fields: title and instructor_id'}), 400
        
        course = Course(
            title=data['title'],
            description=data.get('description', ''),
            instructor_id=data['instructor_id'],
            price=data.get('price', 0.0),
            category=data.get('category', ''),
            level=data.get('level', 'beginner'),
            duration_hours=data.get('duration_hours', 0),
            image_url=data.get('image_url', '')
        )
        
        db.session.add(course)
        db.session.commit()
        
        return jsonify({
            'message': 'Course created successfully',
            'course': course.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/courses', methods=['GET'])
def get_courses():
    """Get all courses with optional filters"""
    try:
        category = request.args.get('category')
        level = request.args.get('level')
        instructor_id = request.args.get('instructor_id', type=int)
        
        query = Course.query
        
        if category:
            query = query.filter_by(category=category)
        if level:
            query = query.filter_by(level=level)
        if instructor_id:
            query = query.filter_by(instructor_id=instructor_id)
        
        courses = query.all()
        
        return jsonify({
            'courses': [course.to_dict() for course in courses],
            'count': len(courses)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    """Get course by ID"""
    try:
        course = Course.query.get_or_404(course_id)
        return jsonify({'course': course.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/courses/<int:course_id>', methods=['PUT'])
def update_course(course_id):
    """Update course"""
    try:
        course = Course.query.get_or_404(course_id)
        data = request.get_json()
        
        if data.get('title'):
            course.title = data['title']
        if data.get('description') is not None:
            course.description = data['description']
        if data.get('price') is not None:
            course.price = data['price']
        if data.get('category'):
            course.category = data['category']
        if data.get('level'):
            course.level = data['level']
        if data.get('duration_hours') is not None:
            course.duration_hours = data['duration_hours']
        if data.get('image_url') is not None:
            course.image_url = data['image_url']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Course updated successfully',
            'course': course.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/courses/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    """Delete course"""
    try:
        course = Course.query.get_or_404(course_id)
        db.session.delete(course)
        db.session.commit()
        
        return jsonify({'message': 'Course deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500



def create_default_courses():
    """Create 4 default courses untuk testing enrollment"""
    try:
        # Check if courses already exist
        existing_courses = Course.query.count()
        if existing_courses >= 4:
            print(f"[INFO] {existing_courses} courses already exist, skipping default courses creation")
            return
        
        # Default courses data
        default_courses = [
            {
                'title': 'Python Programming untuk Pemula',
                'description': 'Pelajari dasar-dasar Python programming dari nol. Kursus ini cocok untuk pemula yang ingin memulai karir di bidang programming.',
                'instructor_id': 1,  # Asumsi instructor dengan ID 1
                'price': 199000.0,
                'category': 'Programming',
                'level': 'beginner',
                'duration_hours': 40,
                'image_url': 'https://via.placeholder.com/400x300?text=Python+Programming'
            },
            {
                'title': 'Web Development dengan React',
                'description': 'Kuasai React untuk membangun aplikasi web modern dan interaktif. Pelajari hooks, state management, dan best practices.',
                'instructor_id': 1,
                'price': 299000.0,
                'category': 'Web Development',
                'level': 'intermediate',
                'duration_hours': 60,
                'image_url': 'https://via.placeholder.com/400x300?text=React+Development'
            },
            {
                'title': 'Data Science dengan Python',
                'description': 'Pelajari analisis data, machine learning, dan visualisasi data menggunakan Python. Cocok untuk yang ingin masuk ke bidang data science.',
                'instructor_id': 1,
                'price': 399000.0,
                'category': 'Data Science',
                'level': 'intermediate',
                'duration_hours': 80,
                'image_url': 'https://via.placeholder.com/400x300?text=Data+Science'
            },
            {
                'title': 'Full Stack Development',
                'description': 'Kursus lengkap untuk menjadi full stack developer. Pelajari frontend, backend, database, dan deployment.',
                'instructor_id': 1,
                'price': 499000.0,
                'category': 'Full Stack',
                'level': 'advanced',
                'duration_hours': 120,
                'image_url': 'https://via.placeholder.com/400x300?text=Full+Stack'
            }
        ]
        
        created_count = 0
        for course_data in default_courses:
            # Check if course with same title already exists
            existing = Course.query.filter_by(title=course_data['title']).first()
            if not existing:
                course = Course(**course_data)
                db.session.add(course)
                created_count += 1
        
        if created_count > 0:
            db.session.commit()
            print(f"[SUCCESS] Created {created_count} default courses")
        else:
            print("[INFO] All default courses already exist")
            
    except Exception as e:
        db.session.rollback()
        print(f"[WARNING] Error creating default courses: {e}")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Create default courses
        create_default_courses()
    port = int(os.getenv('COURSE_SERVICE_PORT', 5002))
    app.run(host='0.0.0.0', port=port, debug=True)