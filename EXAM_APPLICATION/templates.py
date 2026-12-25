BASE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Online Examination System</title>{% block head %}{% endblock %}
<style>
body{font:16px/1.5 system-ui,sans-serif;margin:0;background:#eef1f6;color:#17213a}
header{background:#1f3a68;color:#fff;padding:12px 24px;display:flex;justify-content:space-between;gap:12px}
header a{color:#fff;margin-right:16px}main{max-width:960px;margin:auto;padding:20px}
section{background:#fff;border:1px solid #d5dbe7;border-radius:8px;padding:16px;margin-bottom:16px;overflow-x:auto}
input,select,button{font:inherit;padding:7px 10px;margin:3px;border:1px solid #aab4c8;border-radius:5px}
button{background:#1f3a68;color:#fff;cursor:pointer}button:disabled{opacity:.4}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #e1e5ee;padding:6px;text-align:left}
.msg,noscript div{background:#fff1c2;border:2px solid #b98900;padding:10px;border-radius:6px;margin-bottom:12px}
.bad{color:#b00020}img{width:180px;margin:4px;border:1px solid #ccc}form.inline{display:inline}
</style></head><body>
<noscript><div><b>JavaScript is disabled.</b> Enable it in your browser settings and reload. You cannot take an exam without it.</div></noscript>
{% block body %}{% endblock %}</body></html>"""

LOGIN = """{% extends "base" %}{% block body %}
<header><b>Online Examination System</b></header><main>
{% if msg %}<div class="msg">{{msg}}</div>{% endif %}
<section><h2>Student login</h2><form method="post" action="/login/student">
<input name="name" placeholder="Full name" required><input name="roll" placeholder="Roll number" required>
<button>Log in</button></form></section>
<section><h2>Admin login</h2><form method="post" action="/login/admin">
<input name="username" placeholder="Username" required><input name="password" type="password" placeholder="Password" required>
<button>Log in</button></form></section></main>{% endblock %}"""

ADMIN = """{% extends "base" %}{% block body %}
<header><span><a href="/admin">Manage</a><a href="/admin/monitor">Monitoring and alerts</a></span>
<form method="post" action="/logout"><button>Log out</button></form></header><main>
{% if msg %}<div class="msg">{{msg}}</div>{% endif %}
<section><h2>Students</h2>
<form method="post" action="/admin/student"><input name="name" placeholder="Name" required><input name="roll" placeholder="Roll no" required>
<input name="course" placeholder="Course name" required><select name="subject">{% for s in subjects %}<option>{{s}}</option>{% endfor %}</select>
<button>Save student</button></form>
<form method="post" action="/admin/students/csv" enctype="multipart/form-data">CSV (name, roll_no, course, subject)
<input type="file" name="file" accept=".csv" required><button>Upload students</button></form>
<table><tr><th>Roll</th><th>Name</th><th>Course</th><th>Subject</th><th></th></tr>
{% for s in students %}<tr><td>{{s.roll}}</td><td>{{s.name}}</td><td>{{s.course}}</td><td>{{s.subject}}</td><td>
<form method="post" action="/admin/student/delete"><input type="hidden" name="roll" value="{{s.roll}}">
<input type="hidden" name="subject" value="{{s.subject}}"><button>Remove</button></form></td></tr>{% endfor %}</table></section>
{% for e in exams %}<section><h2>{{e.subject}} exam</h2>
<form method="post" action="/admin/exam"><input type="hidden" name="subject" value="{{e.subject}}">
Start <input type="datetime-local" name="start" value="{{e.input}}">
<label><input type="checkbox" name="show_result" value="1" {% if e.show_result %}checked{% endif %}> Students can see results</label>
<button>Save schedule</button></form>
<p>{% if e.start %}Scheduled at {{e.start|dt}}.{% else %}Not scheduled.{% endif %} {{e.questions|length}} questions, {{e.questions|length}} minutes.</p>
<ol>{% for x in e.questions %}<li>{{x.text}} (answer: {{x.answer|upper}})
<form class="inline" method="post" action="/admin/question/delete"><input type="hidden" name="id" value="{{x.id}}">
<input type="hidden" name="subject" value="{{e.subject}}"><button>Delete</button></form></li>{% endfor %}</ol>
<form method="post" action="/admin/question"><input type="hidden" name="subject" value="{{e.subject}}">
<input name="text" placeholder="Question" size="60" required><br>
{% for k in "abcd" %}<input name="{{k}}" placeholder="Option {{k|upper}}" required>{% endfor %}
<select name="answer">{% for k in "abcd" %}<option value="{{k}}">Correct: {{k|upper}}</option>{% endfor %}</select><button>Add question</button></form>
<form method="post" action="/admin/questions/csv" enctype="multipart/form-data"><input type="hidden" name="subject" value="{{e.subject}}">
CSV (question, a, b, c, d, answer) <input type="file" name="file" accept=".csv" required><button>Upload questions</button></form>
</section>{% endfor %}</main>{% endblock %}"""

MONITOR = """{% extends "base" %}{% block head %}<meta http-equiv="refresh" content="30">{% endblock %}{% block body %}
<header><span><a href="/admin">Manage</a><a href="/admin/monitor">Monitoring and alerts</a></span></header><main>
{% for a in items %}<section><h3>{{a.name}}, roll {{a.roll}}: {{a.subject}}</h3>
<p>Started {{a.started|dt}}. Status: <b>{{a.status}}</b>{% if a.score is not none %}. Score {{a.score}}/{{a.total}}{% endif %}</p>
{% if a.reason %}<p class="bad"><b>Alert:</b> {{a.reason}}</p>{% endif %}
<details><summary>Folder {{a.folder}} ({{a.shots|length}} screenshots)</summary>
<p><a href="/admin/zip/{{a.id}}">Download folder as ZIP</a></p>
{% for s in a.shots %}<a href="/admin/shot/{{a.id}}/{{s}}" target="_blank"><img src="/admin/shot/{{a.id}}/{{s}}" alt="{{s}}" title="{{s}}" loading="lazy"></a>{% endfor %}</details>
</section>{% else %}<p>No attempts yet.</p>{% endfor %}</main>{% endblock %}"""

STUDENT = """{% extends "base" %}{% block head %}<meta http-equiv="refresh" content="20">{% endblock %}{% block body %}
<header><span>{{user.name}}, roll {{user.roll}}</span><form method="post" action="/logout"><button>Log out</button></form></header><main>
<section><h2>Exam schedule</h2><table><tr><th>Subject</th><th>Starts</th><th>Duration</th><th>Result</th></tr>
{% for x in all %}<tr><td>{{x.subject}}</td><td>{{x.start|dt if x.start else "Not scheduled"}}</td><td>{{x.minutes}} min</td>
<td>{{x.result or "Not available"}}</td></tr>{% endfor %}</table></section>
{% if exam %}<section><h2>Take an exam</h2><form method="get">
<select name="subject">{% for m in mine %}<option {% if m.subject==subject %}selected{% endif %} value="{{m.subject}}">{{m.subject}} ({{m.course}})</option>{% endfor %}</select>
<button>Check schedule</button></form>
{% if exam.state=="open" %}<p>{{subject}} is open now.</p><p><a href="/exam/{{subject}}">Go to the exam</a></p>
{% elif exam.state=="upcoming" %}<p>Scheduled for {{exam.start|dt}}.</p>
{% elif exam.state=="running" %}<p>This exam is running in another session.</p>
{% elif exam.state=="done" %}<p>You have attempted this exam ({{exam.attempt.status}}).</p>
{% elif exam.state=="closed" %}<p>The exam window is over.</p>
{% else %}<p>No exam is scheduled.</p>{% endif %}</section>
{% else %}<p>No subjects assigned yet.</p>{% endif %}</main>{% endblock %}"""

EXAM = """{% extends "base" %}{% block body %}
<header><b>{{subject}}</b><span id="timer"></span></header><main>
<section id="intro" data-subject="{{subject}}"><h2>Before you start</h2>
<div class="msg"><b>Do not disable JavaScript.</b> If it is disabled, enable it before starting.</div>
<ul><li>Share your <b>entire screen</b>. A screenshot is taken every minute.</li>
<li>Minimising, switching tab or window, leaving full screen, refreshing or stopping screen sharing ends the exam immediately and alerts the admin.</li>
<li>You get one attempt. Close other apps and notifications first.</li>
<li>Submit appears on the last question after 50% of the exam time.</li></ul>
<button id="share" disabled>1. Share screen</button><button id="start" disabled>2. Start exam</button>
<p id="note" class="bad"></p></section>
<section id="paper" hidden><div id="nav"></div><h3 id="question"></h3><div id="options"></div>
<button id="prev">Previous</button><button id="next">Next</button><button id="submit" hidden>Submit exam</button><p id="hint"></p></section>
<p><a href="/student">Back to dashboard</a></p></main><script src="/exam.js"></script>{% endblock %}"""

PAGES = {"base": BASE, "login": LOGIN, "admin": ADMIN, "monitor": MONITOR, "student": STUDENT, "exam": EXAM}
