# server.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from db import get_conn

app = FastAPI(title="Scripture API Demo")

# -------------------------
# CORS setup
# -------------------------
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------
# Request Models
# -------------------------
class ImageData(BaseModel):
    image_url: str
    description: str

class TextData(BaseModel):
    image_id: int
    text_content: str

# -------------------------
# 1️⃣ Add Image
# -------------------------
@app.post("/image")
def add_image(data: ImageData):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO images (image_url, description)
            VALUES (%s, %s)
            ON CONFLICT (image_url) DO NOTHING
            RETURNING id
        """, (data.image_url, data.description))

        new_id = cur.fetchone()
        conn.commit()
        if new_id:
            return {"image_id": new_id["id"], "message": "Image added"}
        else:
            return {"message": "Image already exists"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()

# -------------------------
# 2️⃣ Add / Update Text (UPSERT)
# -------------------------
@app.post("/text")
def add_text(data: TextData):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO texts (image_id, text_content)
            VALUES (%s, %s)
            ON CONFLICT (image_id)
            DO UPDATE SET text_content = EXCLUDED.text_content
            RETURNING id
        """, (data.image_id, data.text_content))

        new_id = cur.fetchone()["id"]
        conn.commit()
        return {"text_id": new_id, "message": "Text inserted/updated"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()

# -------------------------
# 3️⃣ Get Text by Image ID
# -------------------------
@app.get("/text/{image_id}")
def get_text(image_id: int):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM texts WHERE image_id=%s", (image_id,))
        data = cur.fetchone()
        if not data:
            raise HTTPException(status_code=404, detail="Text not found")
        return data
    finally:
        cur.close()
        conn.close()

# -------------------------
# 4️⃣ Get Image by ID
# -------------------------
@app.get("/image/{image_id}")
def get_image(image_id: int):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM images WHERE id=%s", (image_id,))
        data = cur.fetchone()
        if not data:
            raise HTTPException(status_code=404, detail="Image not found")
        return data
    finally:
        cur.close()
        conn.close()

# -------------------------
# 5️⃣ Get All Images
# -------------------------
@app.get("/images")
def get_all_images():
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM images ORDER BY id")
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

# -------------------------
# 6️⃣ Get Image + Text Details
# -------------------------
@app.get("/pages")
def get_all_pages():
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT i.id AS image_id,
                   i.image_url,
                   i.description,
                   t.text_content
            FROM images i
            LEFT JOIN texts t
            ON i.id = t.image_id
            ORDER BY i.id
        """)
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

# -------------------------
# 7️⃣ Export Dataset
# -------------------------
@app.get("/export")
def export_dataset():
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT i.id AS image_id,
                   i.image_url,
                   i.description,
                   t.text_content
            FROM images i
            LEFT JOIN texts t
            ON i.id = t.image_id
            ORDER BY i.id
        """)
        data = cur.fetchall()
        return JSONResponse(content=data)
    finally:
        cur.close()
        conn.close()