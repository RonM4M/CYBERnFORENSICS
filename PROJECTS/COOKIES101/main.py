from fastapi import Form,FastAPI
from fastapi.responses import FileResponse

app = FastAPI()

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/login")
def login_page():
    return FileResponse("static/login")

@app.post("/login")
async def login(username: str=Form(), password: str = Form()):
    if ( username == "admin" and password == "admin"):
        return {"message":"You logged in","status":"success"};
    else:
        return {"message":"unsuccessful login","status":"failed"}
    
@app.get("/register")
def register_page():
    return FileResponse("static/register")

@app.post("/register")
async def register(username: str = Form(), password: str = Form()):
    return {"message": "registered"}