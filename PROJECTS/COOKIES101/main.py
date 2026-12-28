from fastapi import Form,FastAPI
from fastapi.responses import FileResponse
import sqlite3
import secrets
import time
import shashlib
 
app = FastAPI()

def get_db_connection():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn


def initalize_database():
    conn = get_db_connection()

    conn.execute("""CREATE TABLE IF NOT EXISTS users (id integer primary key autoincrement,
             username text unique not null,
             password text not null) """)
    conn.exectute(""" CREATE TABLE IF NOT EXISTS session( id integer primary key autoincrement,
                  user_id integer not null,
                  session_token TEXT UNIQUE NOT NULL,
                  expires_at NOT NULL,
                  FOREIGN KEY(user_id) REFERENCES user(id))""")
    conn.execute(""" CREATE TABLE IF NOT EXISTS navigation_tokens(id INTEGER PRIMARY KEY AUTOINCREMENT,
                 token_hash TEXT UNIQUE NOT NULL,
                 target TEXT NOT NULL,
                 expires_at INTEGER NOT NULL)""")
    conn.commit()
    conn.close()

initialize_database()

SESSION_DURATION = 1800
NAV_DURATION = 300

def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()

@app.get("/")
def home():
    return FileResponse("static/index.html")

#function to create navigation token
def create_navigation_token(target):
    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)
    
    expiry = int(time.time()) + NAV_DURATION
    
    conn = get_db_connection()
    
    try:
        conn.execute("""
                     INSERT INTO NAVIAGTION_TOKENS (token_hash,target,expires_at) values(?,?,?)""",(token_hash,target,expiry))
        conn.commit()
    finally:
        conn.close()
            
        return token

def check_navigation_access(request,token):
    token = request.cookies.get("nav_token")
    
    if not token:
        return False

    token_hash = hash_token(token)

    conn = get_db_connection()

    try:
        nav = conn.execute(
            """
            SELECT * FROM navigation_tokens
            WHERE token_hash = ? AND target = ?
            """,
            (token_hash, target)
        ).fetchone()

        if not nav:
            return False

        if nav["expires_at"] < int(time.time()):

            conn.execute(
                "DELETE FROM navigation_tokens WHERE token_hash = ?",
                (token_hash,)
            )

            conn.commit()

            return False

        return True

    finally:
        conn.close()
        
        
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
    
    conn = get_db_connection()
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

'''


from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, RedirectResponse
import sqlite3
import secrets
import hashlib
import time

app = FastAPI()


# ---------------- DATABASE ----------------

def get_db_connection():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():

    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            session_token TEXT UNIQUE NOT NULL,
            expires_at INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS navigation_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token_hash TEXT UNIQUE NOT NULL,
            target TEXT NOT NULL,
            expires_at INTEGER NOT NULL
        )
    """)

    conn.commit()
    conn.close()


initialize_database()


# ---------------- CONFIGURATION ----------------

SESSION_DURATION = 1800       # 30 minutes
NAV_DURATION = 300            # 5 minutes


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


# ---------------- HOME PAGE ----------------

@app.get("/")
def home():
    return FileResponse("static/index.html")


# ---------------- NAVIGATION CONTROL ----------------

def create_navigation_token(target):

    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)

    expiry = int(time.time()) + NAV_DURATION

    conn = get_db_connection()

    try:
        conn.execute(
            """
            INSERT INTO navigation_tokens
            (token_hash, target, expires_at)
            VALUES (?, ?, ?)
            """,
            (token_hash, target, expiry)
        )

        conn.commit()

    finally:
        conn.close()

    return token


def check_navigation_access(request, target):

    token = request.cookies.get("nav_token")

    if not token:
        return False

    token_hash = hash_token(token)

    conn = get_db_connection()

    try:
        nav = conn.execute(
            """
            SELECT * FROM navigation_tokens
            WHERE token_hash = ? AND target = ?
            """,
            (token_hash, target)
        ).fetchone()

        if not nav:
            return False

        if nav["expires_at"] < int(time.time()):

            conn.execute(
                "DELETE FROM navigation_tokens WHERE token_hash = ?",
                (token_hash,)
            )

            conn.commit()

            return False

        return True

    finally:
        conn.close()


@app.post("/open-login")
def open_login():

    token = create_navigation_token("login")

    response = RedirectResponse("/login", status_code=303)

    response.set_cookie(
        key="nav_token",
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=NAV_DURATION,
        path="/"
    )

    return response


@app.post("/open-register")
def open_register():

    token = create_navigation_token("register")

    response = RedirectResponse("/register", status_code=303)

    response.set_cookie(
        key="nav_token",
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=NAV_DURATION,
        path="/"
    )

    return response


# ---------------- LOGIN PAGE ----------------

@app.get("/login")
def login_page(request: Request):

    if not check_navigation_access(request, "login"):
        return RedirectResponse("/", status_code=303)

    return FileResponse("static/login.html")


# ---------------- LOGIN PROCESS ----------------

@app.post("/login")
async def login(
    username: str = Form(),
    password: str = Form()
):

    conn = get_db_connection()

    try:

        user = conn.execute(
            """
            SELECT * FROM users
            WHERE username = ? AND password = ?
            """,
            (username, password)
        ).fetchone()

        if not user:
            return {
                "message": "Invalid username or password",
                "status": "failed"
            }

        # Generate random session token
        token = secrets.token_urlsafe(32)

        # Store its hash in the database
        token_hash = hash_token(token)

        expiry = int(time.time()) + SESSION_DURATION

        conn.execute(
            """
            INSERT INTO sessions
            (user_id, session_token, expires_at)
            VALUES (?, ?, ?)
            """,
            (user["id"], token_hash, expiry)
        )

        conn.commit()

        response = RedirectResponse(
            "/dashboard",
            status_code=303
        )

        response.set_cookie(
            key="session_id",
            value=token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=SESSION_DURATION,
            path="/"
        )

        return response

    finally:
        conn.close()


# ---------------- REGISTER PAGE ----------------

@app.get("/register")
def register_page(request: Request):

    if not check_navigation_access(request, "register"):
        return RedirectResponse("/", status_code=303)

    return FileResponse("static/register.html")


# ---------------- REGISTER PROCESS ----------------

@app.post("/register")
async def register(
    username: str = Form(),
    password: str = Form()
):

    conn = get_db_connection()

    try:

        conn.execute(
            """
            INSERT INTO users (username, password)
            VALUES (?, ?)
            """,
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


# ---------------- SESSION VALIDATION ----------------

def get_current_user(request: Request):

    token = request.cookies.get("session_id")

    if not token:
        return None

    token_hash = hash_token(token)

    conn = get_db_connection()

    try:

        user = conn.execute(
            """
            SELECT users.id, users.username, sessions.expires_at
            FROM sessions
            JOIN users ON users.id = sessions.user_id
            WHERE sessions.session_token = ?
            """,
            (token_hash,)
        ).fetchone()

        if not user:
            return None

        if user["expires_at"] < int(time.time()):

            conn.execute(
                "DELETE FROM sessions WHERE session_token = ?",
                (token_hash,)
            )

            conn.commit()

            return None

        return user

    finally:
        conn.close()


# ---------------- DASHBOARD ----------------

@app.get("/dashboard")
def dashboard(request: Request):

    user = get_current_user(request)

    if not user:

        response = RedirectResponse(
            "/login",
            status_code=303
        )

        response.delete_cookie("session_id", path="/")

        return response

    return {
        "message": f"Welcome {user['username']}",
        "status": "authenticated"
    }


# ---------------- LOGOUT ----------------

@app.post("/logout")
def logout(request: Request):

    token = request.cookies.get("session_id")

    if token:

        token_hash = hash_token(token)

        conn = get_db_connection()

        try:

            conn.execute(
                "DELETE FROM sessions WHERE session_token = ?",
                (token_hash,)
            )

            conn.commit()

        finally:
            conn.close()

    response = RedirectResponse("/", status_code=303)

    response.delete_cookie(
        key="session_id",
        path="/",
        httponly=True,
        secure=False,
        samesite="lax"
    )

    return response

'''