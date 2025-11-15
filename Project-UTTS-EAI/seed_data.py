"""
Script untuk menambahkan sample data ke database
"""
import requests
import json
import time

API_BASE = "http://localhost:5000/api"

def wait_for_services():
    """Wait for services to be ready"""
    print("Menunggu services siap...")
    max_retries = 10
    for i in range(max_retries):
        try:
            response = requests.get(f"{API_BASE.replace('/api', '')}/health", timeout=2)
            if response.status_code == 200:
                print("✓ Services siap!")
                return True
        except:
            pass
        time.sleep(1)
        print(f"  Mencoba lagi... ({i+1}/{max_retries})")
    return False

def create_user(username, email, password, full_name, role='student'):
    """Create a user"""
    try:
        response = requests.post(
            f"{API_BASE}/users/register",
            json={
                'username': username,
                'email': email,
                'password': password,
                'full_name': full_name,
                'role': role
            }
        )
        if response.status_code == 201:
            return response.json().get('user')
        elif response.status_code == 400:
            # User mungkin sudah ada, coba login
            login_response = requests.post(
                f"{API_BASE}/users/login",
                json={'username': username, 'password': password}
            )
            if login_response.status_code == 200:
                return login_response.json().get('user')
        return None
    except Exception as e:
        print(f"Error creating user {username}: {str(e)}")
        return None

def create_course(title, description, instructor_id, price, category, level='beginner', duration_hours=10):
    """Create a course"""
    try:
        response = requests.post(
            f"{API_BASE}/courses",
            json={
                'title': title,
                'description': description,
                'instructor_id': instructor_id,
                'price': price,
                'category': category,
                'level': level,
                'duration_hours': duration_hours
            },
            timeout=5
        )
        
        if response.status_code == 201:
            course_data = response.json().get('course')
            if course_data:
                return course_data
            else:
                print(f"   ⚠ Warning: Course '{title}' created but no data returned")
                return None
        else:
            error_msg = response.json().get('error', 'Unknown error')
            print(f"   ✗ Error creating course '{title}': Status {response.status_code} - {error_msg}")
            return None
            
    except requests.exceptions.ConnectionError:
        print(f"   ✗ Connection error creating course '{title}': Service tidak dapat dijangkau")
        return None
    except requests.exceptions.Timeout:
        print(f"   ✗ Timeout creating course '{title}': Service tidak merespon")
        return None
    except Exception as e:
        print(f"   ✗ Error creating course '{title}': {str(e)}")
        return None

def main():
    """Main function to seed data"""
    print("=" * 60)
    print("SEED DATA - EDUPLATFORM")
    print("=" * 60)
    print()
    
    # Wait for services
    if not wait_for_services():
        print("✗ Services tidak tersedia. Pastikan semua services sudah running.")
        return
    
    print()
    print("Membuat sample data...")
    print()
    
    # Create instructors
    print("1. Membuat instructors...")
    instructor1 = create_user('instructor1', 'instructor1@example.com', 'pass123', 'Dr. John Doe', 'instructor')
    instructor2 = create_user('instructor2', 'instructor2@example.com', 'pass123', 'Prof. Jane Smith', 'instructor')
    
    if instructor1:
        print(f"   ✓ Instructor 1: {instructor1['username']} (ID: {instructor1['id']})")
    if instructor2:
        print(f"   ✓ Instructor 2: {instructor2['username']} (ID: {instructor2['id']})")
    
    # Create students
    print()
    print("2. Membuat students...")
    student1 = create_user('student1', 'student1@example.com', 'pass123', 'Alice Student', 'student')
    student2 = create_user('student2', 'student2@example.com', 'pass123', 'Bob Learner', 'student')
    
    if student1:
        print(f"   ✓ Student 1: {student1['username']} (ID: {student1['id']})")
    if student2:
        print(f"   ✓ Student 2: {student2['username']} (ID: {student2['id']})")
    
    # Create courses
    print()
    print("3. Membuat courses...")
    
    created_courses = []
    failed_courses = []
    courses_data = []
    
    if instructor1:
        courses_data = [
            {
                'title': 'Python Programming untuk Pemula',
                'description': 'Belajar Python dari dasar hingga mahir. Cocok untuk pemula yang ingin memulai karir di programming.',
                'instructor_id': instructor1['id'],
                'price': 199000,
                'category': 'Programming',
                'level': 'beginner',
                'duration_hours': 20
            },
            {
                'title': 'Web Development dengan Flask',
                'description': 'Membangun aplikasi web modern menggunakan Flask framework. Belajar REST API, database, dan deployment.',
                'instructor_id': instructor1['id'],
                'price': 299000,
                'category': 'Programming',
                'level': 'intermediate',
                'duration_hours': 30
            },
            {
                'title': 'UI/UX Design Fundamentals',
                'description': 'Pelajari prinsip-prinsip desain UI/UX yang baik. Dari wireframe hingga prototype interaktif.',
                'instructor_id': instructor1['id'],
                'price': 249000,
                'category': 'Design',
                'level': 'beginner',
                'duration_hours': 15
            }
        ]
        
        if instructor2:
            courses_data.extend([
                {
                    'title': 'Digital Marketing Mastery',
                    'description': 'Strategi marketing digital yang efektif. SEO, Social Media Marketing, dan Content Marketing.',
                    'instructor_id': instructor2['id'],
                    'price': 349000,
                    'category': 'Marketing',
                    'level': 'intermediate',
                    'duration_hours': 25
                },
                {
                    'title': 'Business Strategy & Planning',
                    'description': 'Pelajari cara membuat business plan yang solid dan strategi bisnis yang efektif.',
                    'instructor_id': instructor2['id'],
                    'price': 399000,
                    'category': 'Business',
                    'level': 'advanced',
                    'duration_hours': 40
                }
            ])
        
        for course_data in courses_data:
            course = create_course(**course_data)
            if course:
                created_courses.append(course)
                print(f"   ✓ {course['title']} (ID: {course['id']}, Harga: Rp {course['price']:,})")
            else:
                failed_courses.append(course_data['title'])
            # Small delay between requests
            time.sleep(0.5)
        
        if failed_courses:
            print()
            print(f"   ⚠ {len(failed_courses)} course(s) gagal dibuat:")
            for title in failed_courses:
                print(f"      - {title}")
        
        # Verify courses were created by fetching them
        print()
        print("4. Verifikasi courses...")
        try:
            verify_response = requests.get(f"{API_BASE}/courses", timeout=5)
            if verify_response.status_code == 200:
                all_courses = verify_response.json().get('courses', [])
                print(f"   ✓ Total courses di database: {len(all_courses)}")
                if len(all_courses) == 0 and len(created_courses) > 0:
                    print("   ⚠ Warning: Tidak ada courses di database meskipun create berhasil!")
                    print("   ⚠ Kemungkinan masalah dengan database atau Course Service")
                elif len(all_courses) > 0:
                    print(f"   ✓ Courses berhasil dibuat dan tersimpan di database")
            else:
                print(f"   ✗ Error verifikasi courses (Status: {verify_response.status_code})")
                error_data = verify_response.json() if verify_response.headers.get('content-type', '').startswith('application/json') else {}
                if error_data.get('error'):
                    print(f"   Error: {error_data.get('error')}")
        except requests.exceptions.ConnectionError:
            print("   ✗ Tidak dapat terhubung ke API Gateway")
            print("   Pastikan semua services sudah running")
        except Exception as e:
            print(f"   ✗ Error saat verifikasi: {str(e)}")
    else:
        print("   ⚠ Tidak dapat membuat courses: Instructor tidak ditemukan")
    
    print()
    print("=" * 60)
    print("Seed data selesai!")
    print("=" * 60)
    
    # Summary
    print()
    print("Summary:")
    instructors_count = sum([1 for x in [instructor1, instructor2] if x])
    students_count = sum([1 for x in [student1, student2] if x])
    courses_count = len(created_courses) if 'created_courses' in locals() else 0
    
    print(f"  - Instructors: {instructors_count}/2")
    print(f"  - Students: {students_count}/2")
    print(f"  - Courses: {courses_count}/{len(courses_data) if 'courses_data' in locals() else 0}")
    
    print()
    print("Akun untuk testing:")
    print("  Instructor: instructor1 / pass123")
    print("  Student: student1 / pass123")
    print()
    
    if courses_count == 0:
        print("⚠ PERINGATAN: Tidak ada courses yang berhasil dibuat!")
        print("   Pastikan:")
        print("   1. Semua services sudah running")
        print("   2. Course Service dapat diakses")
        print("   3. Database course_service_db sudah dibuat")
        print("   4. Check log Course Service untuk error detail")
    else:
        print("Silakan login di frontend untuk mulai menggunakan platform!")

if __name__ == '__main__':
    main()

