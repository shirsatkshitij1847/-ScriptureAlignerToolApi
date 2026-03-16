
# Scripture API Demo

A simple FastAPI project to manage images and associated text using PostgreSQL.

---

## 1️⃣ Project Files

- `.env` → Store database credentials
- `db.py` → Database connection
- `server.py` → FastAPI application

---

## 2️⃣ Setup

1. **Install dependencies**:

```bash
pip install fastapi uvicorn psycopg2-binary python-dotenv

Create .env with your DB credentials:

DB_HOST=localhost
DB_PORT=5432
DB_NAME=ProgectDb
DB_USER=postgres
DB_PASSWORD=your_password

Create database tables:

CREATE TABLE images (
    id SERIAL PRIMARY KEY,
    image_url TEXT UNIQUE NOT NULL,
    description TEXT
);

CREATE TABLE texts (
    id SERIAL PRIMARY KEY,
    image_id INT UNIQUE REFERENCES images(id),
    text_content TEXT
);

Run the server:

uvicorn server:app --reload
3️⃣ API Endpoints
Method	Endpoint	Description
POST	/image	Add a new image
GET	/image/{image_id}	Get image by ID
GET	/images	Get all images
POST	/text	Add/update text
GET	/text/{image_id}	Get text by image ID
GET	/pages	Get all images with text
GET	/export	Export dataset as JSON