from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

app = FastAPI(title="Python AWS ECS Demo")

@app.get("/demo/data", response_class=PlainTextResponse)
def get_data():
    return "First message from AWS Ecs"

@app.get("/actuator/health")
def health():
    return {"status": "UP"}
