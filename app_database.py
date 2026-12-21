'''import secrets
import sqlite3
import time
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

app = FastAPI(title="Database Session Application")
DB_FILE = "sessions.db"
COOKIE_NAME = "db_session_id"
DEFAULT_SESSION_TTL = 3600  # Default: 1 hour (3600 seconds)

USERS = {
    "admin": {"password": "password123", "role": "Admin"},
    "user1": {"password": "userpass123", "role": "Regular User"},
}


def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


# Create the sessions table on startup
with get_db() as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            username TEXT NOT NULL,
            expires_at REAL NOT NULL
        )
    """)


def get_session_data(session_id: str | None) -> dict | None:
    if not session_id:
        return None
    with get_db() as conn:
        row = conn.execute(
            "SELECT username, expires_at FROM sessions WHERE session_id = ?",
            (session_id,),
        ).fetchone()
        if not row:
            return None
        remaining = int(row["expires_at"] - time.time())
        if remaining <= 0:
            conn.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
            return None
        return {"username": row["username"], "remaining": remaining}


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    session_id = request.cookies.get(COOKIE_NAME)
    session = get_session_data(session_id)
    if session:
        return f"""
        <h1>Home Page — Application 1 (Database Session App)</h1>
        <p>Logged in as <b>{session['username']}</b> (Cookie: <code>{COOKIE_NAME}</code>).</p>
        <p>Time remaining before expiry: <b>{session['remaining']} seconds</b>.</p>
        <a href="/dashboard">Go to Dashboard</a>
        """
    return """
    <h1>Home Page — Application 1 (Database Session App)</h1>
    <p>You are not logged in.</p>
    <a href="/login">Login</a>
    """


@app.get("/login", response_class=HTMLResponse)
def login_page(error: str = ""):
    err_html = f"<p style='color:red;'>{error}</p>" if error else ""
    return f"""
    <h1>Login Page — Application 1 (Database Session)</h1>
    {err_html}
    <form method="post" action="/login">
        <label>Username: <input type="text" name="username" placeholder="admin or user1" required></label><br><br>
        <label>Password: <input type="password" name="password" required></label><br><br>
        <label>Session Expiration (seconds): 
            <input type="number" name="ttl" value="{DEFAULT_SESSION_TTL}" min="5" max="86400" required>
        </label><br><br>
        <button type="submit">Log In</button>
    </form>
    <p><small>Demo credentials: <b>admin / password123</b> or <b>user1 / userpass123</b></small></p>
    <a href="/">Back to Home</a>
    """


@app.post("/login")
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    ttl: int = Form(DEFAULT_SESSION_TTL),
):
    user_record = USERS.get(username)
    if user_record and user_record["password"] == password:
        # Remove any existing session in DB for this browser
        old_session_id = request.cookies.get(COOKIE_NAME)
        with get_db() as conn:
            if old_session_id:
                conn.execute("DELETE FROM sessions WHERE session_id = ?", (old_session_id,))

            # 1. Generate random session ID and insert into SQLite database
            session_id = f"{username}_{secrets.token_urlsafe(24)}"
            expires_at = time.time() + ttl
            conn.execute(
                "INSERT INTO sessions (session_id, username, expires_at) VALUES (?, ?, ?)",
                (session_id, username, expires_at),
            )

        # 2. Send session ID in an HttpOnly cookie
        response = RedirectResponse(url="/dashboard", status_code=303)
        response.set_cookie(
            key=COOKIE_NAME,
            value=session_id,
            httponly=True,
            samesite="lax",
            secure=False,
            max_age=ttl,
        )
        return response

    return RedirectResponse(url="/login?error=Invalid+credentials", status_code=303)


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    session_id = request.cookies.get(COOKIE_NAME)
    session = get_session_data(session_id)

    if not session:
        return RedirectResponse(url="/login?error=Session+expired+or+not+logged+in", status_code=303)

    username = session["username"]
    role = USERS[username]["role"]

    return f"""
    <h1>Dashboard — Application 1 (Protected Page)</h1>
    <p>Welcome, <b>{username}</b> ({role})!</p>
    <ul>
        <li><b>Session Storage:</b> SQLite Database (<code>{DB_FILE}</code>)</li>
        <li><b>Cookie Name:</b> <code>{COOKIE_NAME}</code></li>
        <li><b>Session ID:</b> <code>{session_id}</code></li>
        <li><b>Expires In:</b> {session['remaining']} seconds (refresh to update)</li>
    </ul>
    <form method="post" action="/logout">
        <button type="submit">Logout</button>
    </form>
    <br><a href="/">Home</a>
    """


@app.post("/logout")
def logout(request: Request):
    session_id = request.cookies.get(COOKIE_NAME)
    if session_id:
        with get_db() as conn:
            conn.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))

    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(
        key=COOKIE_NAME,
        httponly=True,
        samesite="lax",
        secure=False,
    )
    return response
'''


import base64
import hashlib
import secrets
import time
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

app = FastAPI(title="Server Memory Session Application")
COOKIE_NAME = "mem_session_id"
DEFAULT_SESSION_TTL = 3600

# Used to scramble/unscramble the session ID in URLs
URL_SECRET_KEY = secrets.token_bytes(32)

SESSIONS: dict[str, dict] = {}

USERS = {
    "admin": {"password": "password123", "role": "Admin"},
    "user1": {"password": "userpass123", "role": "Regular User"},
}


def encode_url_token(session_id: str) -> str:
    """Combines session_id with a random nonce, scrambles it, and Base64-encodes it."""
    nonce = secrets.token_bytes(8)
    raw_bytes = session_id.encode("utf-8")

    # Derive a keystream from the server secret + random nonce
    keystream = hashlib.shake_256(URL_SECRET_KEY + nonce).digest(len(raw_bytes))
    masked = bytes(a ^ b for a, b in zip(raw_bytes, keystream))

    # Prepend the nonce so the server can reverse it later
    payload = nonce + masked
    return base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")


def decode_url_token(token: str | None) -> str | None:
    """Extracts the nonce and decodes the original session_id."""
    if not token:
        return None
    try:
        # Restore stripped Base64 '=' padding
        padded = token + "=" * (-len(token) % 4)
        payload = base64.urlsafe_b64decode(padded.encode("ascii"))
        if len(payload) <= 8:
            return None

        nonce, masked = payload[:8], payload[8:]
        keystream = hashlib.shake_256(URL_SECRET_KEY + nonce).digest(len(masked))
        raw_bytes = bytes(a ^ b for a, b in zip(masked, keystream))
        return raw_bytes.decode("utf-8")
    except Exception:
        return None


def resolve_session_id(request: Request, token: str | None) -> str | None:
    """Checks for an encoded URL token first, then falls back to the raw cookie."""
    decoded = decode_url_token(token)
    if decoded:
        return decoded
    return request.cookies.get(COOKIE_NAME)


def get_session_data(session_id: str | None) -> dict | None:
    if not session_id or session_id not in SESSIONS:
        return None
    record = SESSIONS[session_id]
    remaining = int(record["expires_at"] - time.time())
    if remaining <= 0:
        del SESSIONS[session_id]
        return None
    return {"username": record["username"], "remaining": remaining}


@app.get("/", response_class=HTMLResponse)
def home(request: Request, token: str | None = None):
    session_id = resolve_session_id(request, token)
    session = get_session_data(session_id)
    if session and session_id:
        encoded = encode_url_token(session_id)
        return f"""
        <h1>Home Page — Application 2 (Server Memory Session App)</h1>
        <p>Logged in as <b>{session['username']}</b>.</p>
        <p>Time remaining before expiry: <b>{session['remaining']} seconds</b>.</p>
        <a href="/dashboard?token={encoded}">Go to Dashboard</a>
        """
    return """
    <h1>Home Page — Application 2 (Server Memory Session App)</h1>
    <p>You are not logged in.</p>
    <a href="/login">Login</a>
    """


@app.get("/login", response_class=HTMLResponse)
def login_page(error: str = ""):
    err_html = f"<p style='color:red;'>{error}</p>" if error else ""
    return f"""
    <h1>Login Page — Application 2 (Server Memory Session)</h1>
    {err_html}
    <form method="post" action="/login">
        <label>Username: <input type="text" name="username" placeholder="admin or user1" required></label><br><br>
        <label>Password: <input type="password" name="password" required></label><br><br>
        <label>Session Expiration (seconds): 
            <input type="number" name="ttl" value="{DEFAULT_SESSION_TTL}" min="5" max="86400" required>
        </label><br><br>
        <button type="submit">Log In</button>
    </form>
    <p><small>Demo credentials: <b>admin / password123</b> or <b>user1 / userpass123</b></small></p>
    <a href="/">Back to Home</a>
    """


@app.post("/login")
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    ttl: int = Form(DEFAULT_SESSION_TTL),
):
    user_record = USERS.get(username)
    if user_record and user_record["password"] == password:
        old_session_id = request.cookies.get(COOKIE_NAME)
        if old_session_id in SESSIONS:
            del SESSIONS[old_session_id]

        session_id = f"{username}_{secrets.token_urlsafe(24)}"
        SESSIONS[session_id] = {
            "username": username,
            "expires_at": time.time() + ttl,
        }

        encoded = encode_url_token(session_id)
        response = RedirectResponse(url=f"/dashboard?token={encoded}", status_code=303)
        response.set_cookie(
            key=COOKIE_NAME,
            value=session_id,
            httponly=True,
            samesite="lax",
            secure=False,
            max_age=ttl,
        )
        return response

    return RedirectResponse(url="/login?error=Invalid+credentials", status_code=303)


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, token: str | None = None):
    session_id = resolve_session_id(request, token)
    session = get_session_data(session_id)

    if not session or not session_id:
        return RedirectResponse(url="/login?error=Session+expired+or+not+logged+in", status_code=303)

    username = session["username"]
    role = USERS[username]["role"]
    encoded = encode_url_token(session_id)

    html_content = f"""
    <h1>Dashboard — Application 2 (Protected Page)</h1>
    <p>Welcome, <b>{username}</b> ({role})!</p>
    <p><small>Copy this page's URL and paste it into another browser to join the same session.</small></p>
    <ul>
        <li><b>Session Storage:</b> Server RAM (Python Dictionary)</li>
        <li><b>Real Session ID (in Cookie/RAM):</b> <code>{session_id}</code></li>
        <li><b>Encoded URL Token (with Nonce):</b> <code>{encoded}</code></li>
        <li><b>Expires In:</b> {session['remaining']} seconds (refresh to see the URL nonce change)</li>
    </ul>
    <form method="post" action="/logout?token={encoded}">
        <button type="submit">Logout</button>
    </form>
    <br><a href="/?token={encoded}">Home</a>
    """

    response = HTMLResponse(content=html_content)
    if request.cookies.get(COOKIE_NAME) != session_id:
        response.set_cookie(
            key=COOKIE_NAME,
            value=session_id,
            httponly=True,
            samesite="lax",
            secure=False,
            max_age=session["remaining"],
        )
    return response


@app.post("/logout")
def logout(request: Request, token: str | None = None):
    session_id = resolve_session_id(request, token)
    if session_id in SESSIONS:
        del SESSIONS[session_id]

    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(
        key=COOKIE_NAME,
        httponly=True,
        samesite="lax",
        secure=False,
    )
    return response

