'''import secrets
import time
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

app = FastAPI(title="Server Memory Session Application")
COOKIE_NAME = "mem_session_id"
DEFAULT_SESSION_TTL = 3600  # Default: 1 hour (3600 seconds)

# Server-side RAM storage: {session_id: {"username": str, "expires_at": float}}
SESSIONS: dict[str, dict] = {}

USERS = {
    "admin": {"password": "password123", "role": "Admin"},
    "user1": {"password": "userpass123", "role": "Regular User"},
}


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
def home(request: Request):
    session_id = request.cookies.get(COOKIE_NAME)
    session = get_session_data(session_id)
    if session:
        return f"""
        <h1>Home Page — Application 2 (Server Memory Session App)</h1>
        <p>Logged in as <b>{session['username']}</b> (Cookie: <code>{COOKIE_NAME}</code>).</p>
        <p>Time remaining before expiry: <b>{session['remaining']} seconds</b>.</p>
        <a href="/dashboard">Go to Dashboard</a>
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
        # Remove any existing session in RAM for this browser
        old_session_id = request.cookies.get(COOKIE_NAME)
        if old_session_id in SESSIONS:
            del SESSIONS[old_session_id]

        # Generate unique session ID and store in server RAM
        session_id = f"{username}_{secrets.token_urlsafe(24)}"
        SESSIONS[session_id] = {
            "username": username,
            "expires_at": time.time() + ttl,
        }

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
    <h1>Dashboard — Application 2 (Protected Page)</h1>
    <p>Welcome, <b>{username}</b> ({role})!</p>
    <ul>
        <li><b>Session Storage:</b> Server RAM (Python Dictionary)</li>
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
'''

import secrets
import time
from urllib.parse import urlparse
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

app = FastAPI(title="Server Memory Session Application")
COOKIE_NAME = "mem_session_id"
DEFAULT_SESSION_TTL = 3600  # Default: 1 hour (3600 seconds)

# Server-side RAM storage: {session_id: {"username": str, "expires_at": float}}
SESSIONS: dict[str, dict] = {}

USERS = {
    "admin": {"password": "password123", "role": "Admin"},
    "user1": {"password": "userpass123", "role": "Regular User"},
}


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
def home(request: Request):
    session_id = request.cookies.get(COOKIE_NAME)
    session = get_session_data(session_id)
    if session:
        return f"""
        <h1>Home Page — Application 2 (Server Memory Session App)</h1>
        <p>Logged in as <b>{session['username']}</b> (Cookie: <code>{COOKIE_NAME}</code>).</p>
        <p>Time remaining before expiry: <b>{session['remaining']} seconds</b>.</p>
        <a href="/dashboard">Go to Dashboard</a>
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
def dashboard(request: Request, session_id: str | None = None):
    # Accept session_id from URL if provided via /share-url, otherwise read from cookie
    active_session_id = session_id or request.cookies.get(COOKIE_NAME)
    session = get_session_data(active_session_id)

    if not session or not active_session_id:
        return RedirectResponse(url="/login?error=Session+expired+or+not+logged+in", status_code=303)

    username = session["username"]
    role = USERS[username]["role"]

    html_content = f"""
    <h1>Dashboard — Application 2 (Protected Page)</h1>
    <p>Welcome, <b>{username}</b> ({role})!</p>
    <ul>
        <li><b>Session Storage:</b> Server RAM (Python Dictionary)</li>
        <li><b>Cookie Name:</b> <code>{COOKIE_NAME}</code></li>
        <li><b>Session ID:</b> <code>{active_session_id}</code></li>
        <li><b>Expires In:</b> {session['remaining']} seconds (refresh to update)</li>
    </ul>
    <form method="post" action="/logout">
        <button type="submit">Logout</button>
    </form>
    <br><a href="/share-url">Extract Cookie Session into URL</a> | <a href="/">Home</a>
    """

    response = HTMLResponse(content=html_content)
    # If opened in a new browser via URL, save the cookie there and clean the URL on next reload
    if session_id and request.cookies.get(COOKIE_NAME) != session_id:
        response.set_cookie(
            key=COOKIE_NAME,
            value=session_id,
            httponly=True,
            samesite="lax",
            secure=False,
            max_age=session["remaining"],
        )
    return response


# --- EXTRA ROUTE: Extracts session ID from browser cookie and attaches it to a given URL ---
@app.get("/share-url", response_class=HTMLResponse)
def share_url_page(request: Request, original_url: str = ""):
    session_id = request.cookies.get(COOKIE_NAME)
    session = get_session_data(session_id)

    if not session or not session_id:
        return RedirectResponse(url="/login?error=Please+log+in+first+to+extract+your+cookie", status_code=303)

    generated_html = ""
    if original_url:
        parsed = urlparse(original_url.strip())
        base = f"{parsed.scheme}://{parsed.netloc}{parsed.path}" if parsed.scheme else original_url.split("?")[0]
        attached_url = f"{base}?session_id={session_id}"
        generated_html = f"""
        <div style="background:#eef6ff; padding:12px; border:1px solid #99c2ff; margin-top:15px;">
            <p><b>Extracted Cookie Session ID:</b> <code>{session_id}</code></p>
            <p><b>URL with Attached Session:</b><br>
            <input type="text" value="{attached_url}" style="width:100%; padding:6px;" readonly onclick="this.select()"></p>
        </div>
        """

    default_url = str(request.base_url).rstrip("/") + "/dashboard"
    return f"""
    <h1>Extract Cookie Session & Attach to URL</h1>
    <p>Logged in as <b>{session['username']}</b>. Enter the logged-in URL below to attach your active cookie session to it:</p>
    <form method="get" action="/share-url">
        <label>Original Logged-in URL:<br>
            <input type="text" name="original_url" value="{original_url or default_url}" style="width:450px; padding:6px;" required>
        </label><br><br>
        <button type="submit">Attach Cookie Session to URL</button>
    </form>
    {generated_html}
    <br><a href="/dashboard">Back to Dashboard</a>
    """


@app.post("/logout")
def logout(request: Request):
    session_id = request.cookies.get(COOKIE_NAME)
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
