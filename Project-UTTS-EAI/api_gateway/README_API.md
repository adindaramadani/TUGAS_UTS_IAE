# API Gateway Documentation

## Deskripsi

API Gateway ini bertindak sebagai pintu utama untuk semua layanan di sistem ini. Semua permintaan API akan masuk melalui API Gateway dan diteruskan ke layanan yang sesuai.

## Cara Menjalankan API Gateway

### 1. Instalasi

Pertama, pastikan semua dependensi sudah diinstal dengan menjalankan perintah ini:

```bash
pip install -r requirements.txt
```

### 2. Menjalankan API Gateway
Untuk menjalankan API Gateway, gunakan perintah:

```bash
python api_gateway/app.py
```

API Gateway akan berjalan di port **5000** secara default. Jika port ini sudah digunakan, Anda bisa mengubahnya di file konfigurasi atau environment variable `API_GATEWAY_PORT`.

###

### 3. Mengecek Kesehatan API Gateway

Untuk memeriksa apakah API Gateway dan semua layanan berjalan dengan baik, buka URL berikut di browser atau Postman:

```
GET http://localhost:5000/health
```

Jika semuanya berfungsi, Anda akan mendapatkan respons seperti ini:

```json
{
  "status": "healthy",
  "gateway": "running",
  "services": {
    "user": {
      "status": "healthy",
      "url": "http://localhost:5001"
    },
    "course": {
      "status": "healthy",
      "url": "http://localhost:5002"
    },
    "enrollment": {
      "status": "healthy",
      "url": "http://localhost:5003"
    },
    "payment": {
      "status": "healthy",
      "url": "http://localhost:5004"
    }
  }
}
```

---

## Endpoint API

### A. User Service Endpoints

#### 1. Mendaftar Pengguna Baru

**Method:** `POST`

**URL:** `/api/users/register`

**Body:**

```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "password123",
}
```

**Field Wajib:**
- `username` (string): Username unik
- `email` (string): Email unik
- `password` (string): Password


**Respons Sukses (201):**

```json
{
  "message": "User registered successfully",
  "user": {
    "created_at": "2023-12-01T10:30:00Z",
    "email": "john@example.com",
    "full_name": "John Doe",
    "id": 1,
    "role": "student",
    "username": "johndoe"
  }
}
```

**Respons Error (400):**

```json
{
  "error": "Username already exists"
}
```


#### 2. Login Pengguna

**Method:** `POST`

**URL:** `/api/users/login`

**Body:**

```json
{
  "username": "johndoe",
  "password": "password123"
}
```

**Respons Sukses (200):**

```json
{
  "message": "Login successful",
  "user": {
    "created_at": "2023-12-01T10:30:00Z",
    "email": "john@example.com",
    "full_name": "John Doe",
    "id": 1,
    "role": "student"
    "username": "johndoe"



  }
}
```

**Respons Error (401):**

```json
{
  "error": "Invalid username or password"
}
```

---

#### 3. Mendapatkan Daftar Semua Pengguna

**Method:** `GET`

**URL:** `/api/users`

**Query Parameters (Opsional):**
- `role` (string): Filter berdasarkan role (student, instructor, admin)

**Contoh:**

```
GET /api/users?role=student
```

**Respons Sukses (200):**

```json
{
  "users": [
    {
      "created_at": "2023-12-01T10:30:00Z",
      "email": "john@example.com",
      "full_name": "John Doe",
      "id": 1,
      "role": "student",
      "username": "johndoe"
    },
    {
      "created_at": "2023-12-01T10:30:00Z",
      "email": "john@example.com",
      "full_name": "John Doe",
      "id": 2,
      "role": "student",
      "username": "johndoe"
    }
  ],
  "count": 2
}
```

---

#### 4. Mendapatkan Detail Pengguna Berdasarkan ID

**Method:** `GET`

**URL:** `/api/users/<user_id>`

**Contoh:**

```
GET /api/users/1
```

**Respons Sukses (200):**

```json
{
  "user": {
    "created_at": "2023-12-01T10:30:00Z",
    "email": "john@example.com",
    "full_name": "John Doe",
    "id": 1,
    "role": "student",
    "username": "johndoe"
  }
}
```

**Respons Error (404):**

```json
{
  "error": "User not found"
}
```

---

#### 5. Update Data Pengguna

**Method:** `PUT`

**URL:** `/api/users/<user_id>`

**Body:**

```json
{
  "full_name": "John Doe Updated",
  "email": "johnnew@example.com"
}
```

**Field Opsional (semua bisa diupdate):**
- `username` (string)
- `email` (string)
- `full_name` (string)
- `role` (string)
- `password` (string) - akan di-hash otomatis

**Respons Sukses (200):**

```json
{
  "message": "User updated successfully",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "johnnew@example.com",
    "full_name": "John Doe Updated",
    "role": "student",
    "created_at": "2023-12-01T10:30:00Z"
  }
}
```

---

#### 6. Hapus Pengguna

**Method:** `DELETE`

**URL:** `/api/users/<user_id>`

**Contoh:**

```
DELETE /api/users/1
```

**Respons Sukses (200):**

```json
{
  "message": "User deleted successfully",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "role": "student",
    "created_at": "2023-12-01T10:30:00Z"
  }
}
```

---

### B. Course Service Endpoints

#### 1. Mendapatkan Daftar Semua Kursus

**Method:** `GET`

**URL:** `/api/courses`

**Query Parameters (Opsional):**
- `category` (string): Filter berdasarkan kategori
- `level` (string): Filter berdasarkan level (beginner, intermediate, advanced)
- `instructor_id` (integer): Filter berdasarkan instructor ID

**Contoh:**

```
GET /api/courses?category=Programming&level=beginner
```

**Respons Sukses (200):**

```json
{
  "courses": [
    {
      "id": 1,
      "title": "Python Programming untuk Pemula",
      "description": "Pelajari dasar-dasar Python programming dari nol.",
      "instructor_id": 1,
      "price": 199000.0,
      "category": "Programming",
      "level": "beginner",
      "duration_hours": 40,
      "image_url": "https://via.placeholder.com/400x300?text=Python+Programming",
      "created_at": "2023-12-01T10:00:00Z",
      "updated_at": "2023-12-01T10:00:00Z"
    }
  ],
  "count": 1
}
```

---

#### 2. Membuat Kursus Baru

**Method:** `POST`

**URL:** `/api/courses`

**Body:**

```json
{
  "title": "Python Programming untuk Pemula",
  "description": "Pelajari dasar-dasar Python programming dari nol.",
  "instructor_id": 1,
  "price": 199000.0,
  "category": "Programming",
  "level": "beginner",
  "duration_hours": 40,
  "image_url": "https://via.placeholder.com/400x300?text=Python+Programming"
}
```

**Field Wajib:**
- `title` (string): Judul kursus
- `instructor_id` (integer): ID instructor

**Field Opsional:**
- `description` (string): Deskripsi kursus
- `price` (float): Harga kursus (default: 0.0)
- `category` (string): Kategori kursus
- `level` (string): Level kursus (default: "beginner")
- `duration_hours` (integer): Durasi dalam jam (default: 0)
- `image_url` (string): URL gambar kursus

**Respons Sukses (201):**

```json
{
  "message": "Course created successfully",
  "course": {
    "id": 1,
    "title": "Python Programming untuk Pemula",
    "description": "Pelajari dasar-dasar Python programming dari nol.",
    "instructor_id": 1,
    "price": 199000.0,
    "category": "Programming",
    "level": "beginner",
    "duration_hours": 40,
    "image_url": "https://via.placeholder.com/400x300?text=Python+Programming",
    "created_at": "2023-12-01T10:00:00Z",
    "updated_at": "2023-12-01T10:00:00Z"
  }
}
```

---

#### 3. Mendapatkan Detail Kursus Berdasarkan ID

**Method:** `GET`

**URL:** `/api/courses/<course_id>`

**Contoh:**

```
GET /api/courses/1
```

**Respons Sukses (200):**

```json
{
  "course": {
    "id": 1,
    "title": "Python Programming untuk Pemula",
    "description": "Pelajari dasar-dasar Python programming dari nol.",
    "instructor_id": 1,
    "price": 199000.0,
    "category": "Programming",
    "level": "beginner",
    "duration_hours": 40,
    "image_url": "https://via.placeholder.com/400x300?text=Python+Programming",
    "created_at": "2023-12-01T10:00:00Z",
    "updated_at": "2023-12-01T10:00:00Z"
  }
}
```

---

#### 4. Update Kursus

**Method:** `PUT`

**URL:** `/api/courses/<course_id>`

**Body:**

```json
{
  "title": "Python Programming Advanced",
  "price": 299000.0,
  "level": "intermediate"
}
```

**Field Opsional (semua bisa diupdate):**
- `title` (string)
- `description` (string)
- `price` (float)
- `category` (string)
- `level` (string)
- `duration_hours` (integer)
- `image_url` (string)

**Respons Sukses (200):**

```json
{
  "message": "Course updated successfully",
  "course": {
    "id": 1,
    "title": "Python Programming Advanced",
    "description": "Pelajari dasar-dasar Python programming dari nol.",
    "instructor_id": 1,
    "price": 299000.0,
    "category": "Programming",
    "level": "intermediate",
    "duration_hours": 40,
    "image_url": "https://via.placeholder.com/400x300?text=Python+Programming",
    "created_at": "2023-12-01T10:00:00Z",
    "updated_at": "2023-12-01T11:00:00Z"
  }
}
```

---

#### 5. Hapus Kursus

**Method:** `DELETE`

**URL:** `/api/courses/<course_id>`

**Contoh:**

```
DELETE /api/courses/1
```

**Respons Sukses (200):**

```json
{
  "message": "Course deleted successfully"
}
```

---

### C. Enrollment Service Endpoints

#### 1. Mendapatkan Daftar Semua Enrollment

**Method:** `GET`

**URL:** `/api/enrollments`

**Query Parameters (Opsional):**
- `student_id` (integer): Filter berdasarkan student ID
- `course_id` (integer): Filter berdasarkan course ID
- `status` (string): Filter berdasarkan status (active, completed, cancelled)

**Contoh:**

```
GET /api/enrollments?student_id=1&status=active
```

**Respons Sukses (200):**

```json
{
  "enrollments": [
    {
      "id": 1,
      "student_id": 1,
      "course_id": 1,
      "enrolled_at": "2023-12-01T12:00:00Z",
      "status": "active",
      "progress": 0.0
    }
  ],
  "count": 1
}
```

---

#### 2. Membuat Enrollment Baru

**Method:** `POST`

**URL:** `/api/enrollments`

**Body:**

```json
{
  "student_id": 1,
  "course_id": 1
}
```

**Field Wajib:**
- `student_id` (integer): ID student
- `course_id` (integer): ID course

**Field Opsional:**
- `status` (string): Status enrollment (default: "active")
- `progress` (float): Progress 0-100 (default: 0.0)

**Respons Sukses (201):**

```json
{
  "message": "Enrollment created successfully",
  "enrollment": {
    "id": 1,
    "student_id": 1,
    "course_id": 1,
    "enrolled_at": "2023-12-01T12:00:00Z",
    "status": "active",
    "progress": 0.0
  }
}
```

**Respons Error (400):**

```json
{
  "error": "Student or course not found"
}
```

atau

```json
{
  "error": "Student already enrolled in this course"
}
```

---

#### 3. Mendapatkan Detail Enrollment Berdasarkan ID

**Method:** `GET`

**URL:** `/api/enrollments/<enrollment_id>`

**Contoh:**

```
GET /api/enrollments/1
```

**Respons Sukses (200):**

```json
{
  "enrollment": {
    "id": 1,
    "student_id": 1,
    "course_id": 1,
    "enrolled_at": "2023-12-01T12:00:00Z",
    "status": "active",
    "progress": 0.0
  }
}
```

---

#### 4. Update Enrollment

**Method:** `PUT`

**URL:** `/api/enrollments/<enrollment_id>`

**Body:**

```json
{
  "status": "completed",
  "progress": 100.0
}
```

**Field Opsional:**
- `status` (string): Status enrollment (active, completed, cancelled)
- `progress` (float): Progress 0-100

**Respons Sukses (200):**

```json
{
  "message": "Enrollment updated successfully",
  "enrollment": {
    "id": 1,
    "student_id": 1,
    "course_id": 1,
    "enrolled_at": "2023-12-01T12:00:00Z",
    "status": "completed",
    "progress": 100.0
  }
}
```

---

#### 5. Hapus Enrollment

**Method:** `DELETE`

**URL:** `/api/enrollments/<enrollment_id>`

**Contoh:**

```
DELETE /api/enrollments/1
```

**Respons Sukses (200):**

```json
{
  "message": "Enrollment deleted successfully"
}
```

---

### D. Payment Service Endpoints

#### 1. Mendapatkan Daftar Semua Payment

**Method:** `GET`

**URL:** `/api/payments`

**Query Parameters (Opsional):**
- `user_id` (integer): Filter berdasarkan user ID
- `course_id` (integer): Filter berdasarkan course ID
- `status` (string): Filter berdasarkan status (pending, completed, failed, refunded)

**Contoh:**

```
GET /api/payments?user_id=1&status=completed
```

**Respons Sukses (200):**

```json
{
  "payments": [
    {
      "id": 1,
      "user_id": 1,
      "course_id": 1,
      "amount": 199000.0,
      "payment_method": "credit_card",
      "status": "completed",
      "transaction_id": "TXN20231201120000ABCD",
      "payment_date": "2023-12-01T12:00:00Z",
      "created_at": "2023-12-01T12:00:00Z"
    }
  ],
  "count": 1
}
```

---

#### 2. Membuat Payment Baru

**Method:** `POST`

**URL:** `/api/payments`

**Body:**

```json
{
  "user_id": 1,
  "course_id": 1,
  "amount": 199000.0,
  "payment_method": "credit_card"
}
```

**Field Wajib:**
- `user_id` (integer): ID user
- `course_id` (integer): ID course
- `amount` (float): Jumlah pembayaran
- `payment_method` (string): Metode pembayaran (credit_card, bank_transfer, e_wallet)

**Field Opsional:**
- `status` (string): Status payment (default: "pending")
- `transaction_id` (string): ID transaksi (auto-generated jika tidak diisi)

**Respons Sukses (201):**

```json
{
  "message": "Payment created successfully",
  "payment": {
    "id": 1,
    "user_id": 1,
    "course_id": 1,
    "amount": 199000.0,
    "payment_method": "credit_card",
    "status": "pending",
    "transaction_id": "TXN20231201120000ABCD",
    "payment_date": "2023-12-01T12:00:00Z",
    "created_at": "2023-12-01T12:00:00Z"
  }
}
```

**Respons Error (400):**

```json
{
  "error": "User or course not found"
}
```

---

#### 3. Mendapatkan Detail Payment Berdasarkan ID

**Method:** `GET`

**URL:** `/api/payments/<payment_id>`

**Contoh:**

```
GET /api/payments/1
```

**Respons Sukses (200):**

```json
{
  "payment": {
    "id": 1,
    "user_id": 1,
    "course_id": 1,
    "amount": 199000.0,
    "payment_method": "credit_card",
    "status": "completed",
    "transaction_id": "TXN20231201120000ABCD",
    "payment_date": "2023-12-01T12:00:00Z",
    "created_at": "2023-12-01T12:00:00Z"
  }
}
```

---

#### 4. Update Status Payment

**Method:** `PUT`

**URL:** `/api/payments/<payment_id>/status`

**Body:**

```json
{
  "status": "completed"
}
```

**Field Wajib:**
- `status` (string): Status payment baru (pending, completed, failed, refunded)

**Respons Sukses (200):**

```json
{
  "message": "Payment status updated successfully",
  "payment": {
    "id": 1,
    "user_id": 1,
    "course_id": 1,
    "amount": 199000.0,
    "payment_method": "credit_card",
    "status": "completed",
    "transaction_id": "TXN20231201120000ABCD",
    "payment_date": "2023-12-01T12:00:00Z",
    "created_at": "2023-12-01T12:00:00Z"
  }
}
```

---

## Error Handling

Semua endpoint akan mengembalikan error response dengan format berikut:

**Error Response (400/404/500):**

```json
{
  "error": "Error message description"
}
```

**Status Code:**
- `200`: Success
- `201`: Created
- `400`: Bad Request (validation error, missing fields)
- `404`: Not Found
- `405`: Method Not Allowed
- `500`: Internal Server Error
- `503`: Service Unavailable (service tidak bisa diakses)

---

## Testing dengan cURL

Berikut beberapa contoh penggunaan API dengan cURL:

### Register User

```bash
curl -X POST http://localhost:5000/api/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "password123",
    "full_name": "John Doe"
  }'
```

### Login

```bash
curl -X POST http://localhost:5000/api/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "password123"
  }'
```

### Get All Courses

```bash
curl -X GET http://localhost:5000/api/courses
```


## Troubleshooting

### API Gateway tidak bisa start

1. Cek apakah port 5000 sudah digunakan:
   ```bash
   # Windows
   netstat -ano | findstr :5000
   
   # Linux/Mac
   lsof -i :5000
   ```

2. Kill process yang menggunakan port tersebut atau ubah port di `.env`


### Error 503 Service Unavailable

Ini berarti service yang diminta tidak bisa diakses. Pastikan:
- Service sudah running
- Port service sudah benar
- Tidak ada firewall yang memblokir
