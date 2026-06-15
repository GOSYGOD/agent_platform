from fastapi import FastAPI

app = FastAPI(title="Agent Env Demo")


@app.get("/")
def read_root():
    return {"message": "Hello from Agent Env", "status": "ok"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
