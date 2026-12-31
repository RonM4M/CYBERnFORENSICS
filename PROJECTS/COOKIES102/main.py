from fastapi import FastAPI, Request, Form
from fastapi.responses import FileResponse, RedirectResponse
import sqlite3
import secrets
import time
import hashlib

app = FastAPI()

@app.get("/")
def home():
    return FileResponse("templates/index.html")