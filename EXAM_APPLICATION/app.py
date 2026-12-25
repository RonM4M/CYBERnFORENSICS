import csv, io, json, os, re, secrets, shutil, sqlite3, time, zipfile
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Request, Form, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse, Response
from jinja2 import Environment, DictLoader
from templates import PAGES

BASE = Path(__file__).parent
DB, SHOTS = BASE / "exam.db", BASE / "screenshots"
SHOTS.mkdir(exist_ok=True)
SUBJECTS = ["Basic Math", "Basic Physics", "Basic Biology"]
ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASS = os.getenv("ADMIN_PASS", "admin123")

app = FastAPI(title="Online Examination System")
env = Environment(loader=DictLoader(PAGES), autoescape=True)
env.filters["dt"] = lambda t: datetime.fromtimestamp(t).strftime("%I:%M %p, %d-%m-%Y")


def q(sql, *args):
    con = sqlite3.connect(DB, timeout=10)
    con.row_factory = sqlite3.Row
    try:
        with con:
            return con.execute(sql, args).fetchall()
    finally:
        con.close()


for stmt in [
    "CREATE TABLE IF NOT EXISTS students(roll TEXT, name TEXT, course TEXT, subject TEXT, UNIQUE(roll,subject))",
    "CREATE TABLE IF NOT EXISTS exams(subject TEXT PRIMARY KEY, start REAL, show_result INT DEFAULT 0)",
    "CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, text TEXT, a TEXT, b TEXT, c TEXT, d TEXT, answer TEXT)",
    "CREATE TABLE IF NOT EXISTS sessions(sid TEXT PRIMARY KEY, role TEXT, roll TEXT, name TEXT, expires REAL)",
    """CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY AUTOINCREMENT, roll TEXT, name TEXT, subject TEXT,
       sched REAL, sid TEXT, token TEXT, paper TEXT, answers TEXT DEFAULT '{}', started REAL, ends REAL,
       last_seen REAL, status TEXT DEFAULT 'active', reason TEXT, score INT, UNIQUE(roll,subject,sched))""",
]:
    q(stmt)
for s in SUBJECTS:
    q("INSERT OR IGNORE INTO exams(subject) VALUES(?)", s)


# ---------- helpers ----------
def page(name, **ctx):
    return HTMLResponse(env.get_template(name).render(**ctx), headers={"Cache-Control": "no-store"})

def go(url, msg=""):
    return RedirectResponse(url + (f"?msg={quote(msg)}" if msg else ""), 303)

def session(request, role):
    rows = q("SELECT * FROM sessions WHERE sid=? AND role=? AND expires>?",
             request.cookies.get("sid", ""), role, time.time())
    if not rows:
        raise HTTPException(303, headers={"Location": "/"})
    return rows[0]


def login_as(role, roll="", name=""):
    sid = secrets.token_urlsafe(32)
    q("INSERT INTO sessions VALUES(?,?,?,?,?)", sid, role, roll, name, time.time() + 8 * 3600)
    res = go("/admin" if role == "admin" else "/student")
    res.set_cookie("sid", sid, httponly=True, samesite="strict", max_age=8 * 3600)
    return res

def finish(attempt_id, status, reason=""):
    a = q("SELECT * FROM attempts WHERE id=?", attempt_id)[0]
    paper, answers = json.loads(a["paper"]), json.loads(a["answers"])
    score = sum(answers.get(str(x["id"])) == x["answer"] for x in paper)
    q("UPDATE attempts SET status=?, reason=?, score=? WHERE id=? AND status='active'",
      status, reason, score, attempt_id)

def sweep():
    """Close attempts that ran out of time or stopped sending heartbeats."""
    now = time.time()
    for a in q("SELECT * FROM attempts WHERE status='active'"):
        if now > a["ends"] + 15:
            finish(a["id"], "submitted", "Auto-submitted: time over")
        elif now - a["last_seen"] > 45:
            finish(a["id"], "terminated", "Lost contact (browser closed, JavaScript disabled or network lost)")


# ---------- login ----------
@app.get("/")
def home(msg: str = ""):
    return page("login", msg=msg)

@app.post("/login/admin")
def admin_login(username: str = Form(...), password: str = Form(...)):
    ok = secrets.compare_digest(username.encode(), ADMIN_USER.encode()) and \
         secrets.compare_digest(password.encode(), ADMIN_PASS.encode())
    return login_as("admin") if ok else go("/", "Wrong admin username or password")

@app.post("/login/student")
def student_login(name: str = Form(...), roll: str = Form(...)):
    rows = q("SELECT * FROM students WHERE roll=? AND lower(name)=lower(?)", roll.strip(), name.strip())
    if not rows:
        return go("/", "No student found with that name and roll number")
    return login_as("student", rows[0]["roll"], rows[0]["name"])

@app.post("/logout")
def logout(request: Request):
    q("DELETE FROM sessions WHERE sid=?", request.cookies.get("sid", ""))
    res = go("/")
    res.delete_cookie("sid")
    return res


# ---------- admin ----------
@app.get("/admin")
def admin(request: Request, msg: str = ""):
    session(request, "admin")
    exams = []
    for e in q("SELECT * FROM exams"):
        exams.append(dict(e, questions=q("SELECT * FROM questions WHERE subject=?", e["subject"]),
                          input=datetime.fromtimestamp(e["start"]).strftime("%Y-%m-%dT%H:%M") if e["start"] else ""))
    return page("admin", msg=msg, exams=exams, subjects=SUBJECTS,
                students=q("SELECT * FROM students ORDER BY roll, subject"))

def add_student(name, roll, course, subject):
    subject = next((s for s in SUBJECTS if s.lower() == subject.strip().lower()), None)
    if not (subject and name.strip() and roll.strip()):
        return False
    old = q("SELECT name FROM students WHERE roll=?", roll.strip())
    if old and old[0]["name"].lower() != name.strip().lower():
        return False  # one roll number belongs to one student
    q("INSERT OR REPLACE INTO students VALUES(?,?,?,?)", roll.strip(), name.strip(), course.strip(), subject)
    return True

@app.post("/admin/student")
def student_add(request: Request, name: str = Form(...), roll: str = Form(...),
                course: str = Form(...), subject: str = Form(...)):
    session(request, "admin")
    ok = add_student(name, roll, course, subject)
    return go("/admin", "Student saved" if ok else "Not saved: roll number belongs to another name, or invalid data")

@app.post("/admin/student/delete")
def student_delete(request: Request, roll: str = Form(...), subject: str = Form(...)):
    session(request, "admin")
    q("DELETE FROM students WHERE roll=? AND subject=?", roll, subject)
    return go("/admin", "Student removed")

async def read_csv(file):
    try:
        text = (await file.read()).decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(400, "Save the CSV with UTF-8 encoding")
    return [{k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
            for r in csv.DictReader(io.StringIO(text))]

@app.post("/admin/students/csv")
async def students_csv(request: Request, file: UploadFile = File(...)):
    session(request, "admin")
    rows = await read_csv(file)
    n = sum(add_student(r.get("name", ""), r.get("roll_no", ""), r.get("course", ""), r.get("subject", "")) for r in rows)
    return go("/admin", f"Imported {n} of {len(rows)} rows")

@app.post("/admin/exam")
def set_exam(request: Request, subject: str = Form(...), start: str = Form(""), show_result: str = Form("")):
    session(request, "admin")
    try:
        ts = datetime.fromisoformat(start).timestamp() if start else None
    except ValueError:
        return go("/admin", "Invalid date or time")
    q("UPDATE exams SET start=?, show_result=? WHERE subject=?", ts, int(bool(show_result)), subject)
    return go("/admin", f"{subject} updated")

def locked(subject):
    e = q("SELECT start FROM exams WHERE subject=?", subject)
    n = q("SELECT count(*) n FROM questions WHERE subject=?", subject)[0]["n"]
    return bool(e and e[0]["start"] and e[0]["start"] <= time.time() < e[0]["start"] + n * 60)

def add_question(subject, text, a, b, c, d, answer):
    answer = answer.strip().lower()
    if subject not in SUBJECTS or answer not in ("a", "b", "c", "d") or not all(x.strip() for x in (text, a, b, c, d)):
        return False
    q("INSERT INTO questions(subject,text,a,b,c,d,answer) VALUES(?,?,?,?,?,?,?)", subject, text, a, b, c, d, answer)
    return True

@app.post("/admin/question")
def question_add(request: Request, subject: str = Form(...), text: str = Form(...), a: str = Form(...),
                 b: str = Form(...), c: str = Form(...), d: str = Form(...), answer: str = Form(...)):
    session(request, "admin")
    if locked(subject):
        return go("/admin", "Questions are locked while this exam is running")
    ok = add_question(subject, text, a, b, c, d, answer)
    return go("/admin", "Question added" if ok else "Invalid question")

@app.post("/admin/questions/csv")
async def questions_csv(request: Request, subject: str = Form(...), file: UploadFile = File(...)):
    session(request, "admin")
    if locked(subject):
        return go("/admin", "Questions are locked while this exam is running")
    rows = await read_csv(file)
    n = sum(add_question(subject, *(r.get(k, "") for k in ("question", "a", "b", "c", "d", "answer"))) for r in rows)
    return go("/admin", f"Imported {n} of {len(rows)} questions")

@app.post("/admin/question/delete")
def question_delete(request: Request, id: int = Form(...), subject: str = Form(...)):
    session(request, "admin")
    if locked(subject):
        return go("/admin", "Questions are locked while this exam is running")
    q("DELETE FROM questions WHERE id=? AND subject=?", id, subject)
    return go("/admin", "Question deleted")

def folder(a):
    clean = lambda s: re.sub(r"[^\w-]+", "-", s)
    return SHOTS / f"{clean(a['name'])}_{clean(a['roll'])}_{clean(a['subject'])}_attempt{a['id']}"

@app.get("/admin/monitor")
def monitor(request: Request):
    session(request, "admin")
    sweep()
    items = []
    for a in q("SELECT * FROM attempts ORDER BY id DESC"):
        d = folder(a)
        items.append(dict(a, total=len(json.loads(a["paper"])), folder=d.name,
                          shots=sorted(p.name for p in d.glob("*.jpg"))))
    return page("monitor", items=items)

@app.get("/admin/shot/{attempt_id}/{name}")
def shot_view(request: Request, attempt_id: int, name: str):
    session(request, "admin")
    rows = q("SELECT * FROM attempts WHERE id=?", attempt_id)
    if not rows or not re.fullmatch(r"[\w-]+\.jpg", name) or not (folder(rows[0]) / name).is_file():
        raise HTTPException(404)
    return FileResponse(folder(rows[0]) / name)

@app.get("/admin/zip/{attempt_id}")
def shot_zip(request: Request, attempt_id: int):
    session(request, "admin")
    rows = q("SELECT * FROM attempts WHERE id=?", attempt_id)
    if not rows:
        raise HTTPException(404)
    d, buf = folder(rows[0]), io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for p in sorted(d.glob("*.jpg")):
            z.write(p, f"{d.name}/{p.name}")
    return Response(buf.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="attempt{attempt_id}.zip"'})


# ---------- student ----------
def status_of(user, subject):
    e = q("SELECT * FROM exams WHERE subject=?", subject)[0]
    n = q("SELECT count(*) n FROM questions WHERE subject=?", subject)[0]["n"]
    a = q("SELECT * FROM attempts WHERE roll=? AND subject=? ORDER BY id DESC LIMIT 1", user["roll"], subject)
    a = a[0] if a else None
    now, start = time.time(), e["start"]
    if a and a["sched"] == start:
        state = "running" if a["status"] == "active" else "done"
    elif not start:
        state = "none"
    elif now < start:
        state = "upcoming"
    elif n and now < start + n * 60:
        state = "open"
    else:
        state = "closed"
    result = f"{a['score']} / {len(json.loads(a['paper']))}" if a and a["status"] != "active" and e["show_result"] else None
    return dict(subject=subject, start=start, minutes=n, state=state, attempt=a, result=result)

@app.get("/student")
def student(request: Request, subject: str = ""):
    user = session(request, "student")
    sweep()
    mine = q("SELECT * FROM students WHERE roll=? ORDER BY subject", user["roll"])
    names = [m["subject"] for m in mine]
    if subject not in names:
        subject = names[0] if names else ""
    return page("student", user=user, mine=mine, subject=subject,
                exam=status_of(user, subject) if subject else None,
                all=[status_of(user, s) for s in names])

def enrolled(user, subject):
    if not q("SELECT 1 FROM students WHERE roll=? AND subject=?", user["roll"], subject):
        raise HTTPException(403, "You are not enrolled in this subject")

@app.get("/exam/{subject}")
def exam_page(request: Request, subject: str):
    user = session(request, "student")
    enrolled(user, subject)
    return page("exam", subject=subject)


# ---------- exam API ----------
@app.post("/api/start")
def start_exam(request: Request, subject: str = Form(...)):
    user = session(request, "student")
    enrolled(user, subject)
    sweep()
    st = status_of(user, subject)
    if st["state"] != "open":
        messages = {"running": "This exam is already running in another session.", "done": "You have already attempted this exam.",
                    "upcoming": "The exam has not started yet.", "none": "No exam is scheduled.", "closed": "The exam window is over."}
        raise HTTPException(409, messages[st["state"]])
    paper = [dict(r) for r in q("SELECT * FROM questions WHERE subject=? ORDER BY id", subject)]
    now, total = time.time(), len(paper) * 60
    ends, token = st["start"] + total, secrets.token_urlsafe(32)
    try:
        q("INSERT INTO attempts(roll,name,subject,sched,sid,token,paper,started,ends,last_seen) VALUES(?,?,?,?,?,?,?,?,?,?)",
          user["roll"], user["name"], subject, st["start"], user["sid"], token, json.dumps(paper), now, ends, now)
    except sqlite3.IntegrityError:
        raise HTTPException(409, "This exam is already running in another session.")
    return {"token": token, "remaining": ends - now, "submit_after": max(0, st["start"] + total / 2 - now),
            "questions": [{k: x[k] for k in ("id", "text", "a", "b", "c", "d")} for x in paper]}

def active(request, token):
    user = session(request, "student")
    rows = q("SELECT * FROM attempts WHERE token=? AND sid=? AND status='active'", token, user["sid"])
    if not rows:
        raise HTTPException(409, "This exam is closed.")
    return rows[0]

@app.post("/api/heartbeat")
def heartbeat(request: Request, token: str = Form(...)):
    a = active(request, token)
    q("UPDATE attempts SET last_seen=? WHERE id=?", time.time(), a["id"])
    return {"ok": True}

@app.post("/api/answer")
def answer(request: Request, token: str = Form(...), qid: int = Form(...), choice: str = Form(...)):
    a = active(request, token)
    if time.time() > a["ends"] + 15 or choice not in ("a", "b", "c", "d"):
        raise HTTPException(400, "Answer not accepted")
    q("UPDATE attempts SET answers=json_set(answers, ?, ?), last_seen=? WHERE id=?",
      f'$."{qid}"', choice, time.time(), a["id"])
    return {"ok": True}

@app.post("/api/submit")
def submit(request: Request, token: str = Form(...)):
    a = active(request, token)
    half = a["sched"] + (a["ends"] - a["sched"]) / 2
    if time.time() < half - 2:
        raise HTTPException(400, "You can submit only after 50% of the exam time")
    finish(a["id"], "submitted")
    return {"ok": True}

@app.post("/api/violation")
def violation(request: Request, token: str = Form(...), reason: str = Form(...)):
    finish(active(request, token)["id"], "terminated", reason[:200])
    return {"ok": True}

@app.post("/api/screenshot")
async def screenshot(request: Request, token: str = Form(...), file: UploadFile = File(...)):
    a = active(request, token)
    data = await file.read(5_000_001)
    d = folder(a)
    if len(data) > 5_000_000 or not data.startswith(b"\xff\xd8") or len(list(d.glob("*.jpg"))) > (a["ends"] - a["sched"]) // 60 + 2:
        raise HTTPException(400, "Screenshot rejected")
    d.mkdir(exist_ok=True)
    minute = int((time.time() - a["started"] + 5) // 60)
    (d / f"min{minute:03}_{datetime.now():%Y%m%d-%H%M%S}.jpg").write_bytes(data)
    return {"ok": True}

@app.get("/exam.js")
def exam_js():
    return FileResponse(BASE / "exam.js", media_type="application/javascript")
