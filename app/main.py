import os

from fastapi import FastAPI

APP_NAME = "AWS Delivery Platform API"
APP_VERSION = os.environ.get("APP_VERSION", "dev")

app = FastAPI(title=APP_NAME)


@app.get("/")
def root():
    return {
        "name": APP_NAME,
        "message": "Welcome to the multi-environment AWS delivery platform.",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/version")
def version():
    return {"version": APP_VERSION}