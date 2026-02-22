from pydantic import BaseModel

class Settings(BaseModel):
    app_name: str = "Qubit Quest Metal API"

settings = Settings()
