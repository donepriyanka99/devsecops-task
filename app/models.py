from sqlalchemy import Column, Integer, String
from app.database import Base

class Data(Base):
    __tablename__ = "data"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String)
    payload = Column(String)
 
