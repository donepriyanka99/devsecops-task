from pydantic import BaseModel, Field

class DataCreate(BaseModel):
    user_id: str = Field(min_length=1, max_length=50)
    payload: str = Field(min_length=1, max_length=500)
 
