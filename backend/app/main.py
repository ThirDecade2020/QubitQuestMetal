from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import bell

app = FastAPI(title="Qubit Quest Metal API")

# Allow all origins for demo purposes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "Qubit Quest Metal Backend Running"}

app.include_router(bell.router)
