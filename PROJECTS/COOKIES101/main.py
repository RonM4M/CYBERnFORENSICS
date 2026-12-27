from fastapi import Form,FastAPI
from fastapi.responses import FileResponse
import sqlite3

app = FastAPI()

def get_db_connection():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn

conn = get_db_connection()

conn.execute("""CREATE TABLE IF NOT EXISTS users (id integer primary key autoincrement,
             username text unique not null,
             password text not null) """)

conn.commit()
conn.close()

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/login")
def login_page():
    return FileResponse("static/login.html")

@app.post("/login")
async def login(username: str=Form(), password: str = Form()):
    
    conn =get_db_connection()
    try:
        user = conn.execute("SELECT * FROM USERS WHERE USERNAME = ? AND PASSWORD = ?", (username,password)).fetchone()
        if user:        
            return {"message":"You logged in","status":"success"};
        else:
            return {"message":"unsuccessful login","status":"failed"}
    finally:
        conn.close()
        
@app.get("/register")
def register_page():
    return FileResponse("static/register.html")

@app.post("/register")
async def register(username: str = Form(), password: str = Form()):
    
    conn - get_db_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )

        conn.commit()

        return {
            "message": "User registered successfully",
            "status": "success"
        }

    except sqlite3.IntegrityError:

        return {
            "message": "Username already exists",
            "status": "failed"
        }

    finally:
        conn.close()
