from config.db import Base
from sqlalchemy import Column, Integer, String

class User(Base):
    __tablename__ = "users"

    password = Column(String(256))
    name = Column(String, index=True)
    role = Column(String, default="user")
    email = Column(String, unique=True, index=True)
    id = Column(Integer, primary_key=True, index=True)
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role
        }
        
        
class History(Base):
    __tablename__ = "history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String)
    result = Column(String)
    confidence = Column(String)
    status = Column(String, default="completed")
    start_timestamp = Column(String)
    end_timestamp = Column(String)
    output_video_url= Column(String)
    processing_time= Column(String)
    
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "result": self.result,
            "confidence": self.confidence,
            "status": self.status,
            "start_timestamp": self.start_timestamp,
            "end_timestamp": self.end_timestamp,
            "output_video_url": self.output_video_url,
            "processing_time": self.processing_time
        }    

