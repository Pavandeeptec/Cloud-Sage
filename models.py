from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class CostRecord(Base):
    __tablename__ = 'cost_records'
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.utcnow)
    service_name = Column(String, index=True)
    cost = Column(Float)
    usage_amount = Column(Float)
    region = Column(String)

class PredictionRecord(Base):
    __tablename__ = 'prediction_records'
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.utcnow)
    predicted_cost = Column(Float)
    actual_cost = Column(Float, nullable=True)
    confidence_interval_lower = Column(Float)
    confidence_interval_upper = Column(Float)

class AnomalyRecord(Base):
    __tablename__ = 'anomaly_records'
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.utcnow)
    service_name = Column(String)
    cost = Column(Float)
    expected_cost = Column(Float)
    anomaly_score = Column(Float)
    description = Column(String)

# Database setup
DATABASE_URL = "sqlite:///./cloud_cost.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()