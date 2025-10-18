from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .db import Base
from enum import Enum

class Release(Base):
    __tablename__ = "releases"
    id = Column(Integer, primary_key=True)
    service = Column(String, nullable=False)
    version = Column(String, unique=True, nullable=False)
    artifact_path = Column(String, nullable=False)
    
class Deployment(Base):
    __tablename__ = "deployments"
    id = Column(Integer, primary_key=True)
    release_id = Column(Integer, ForeignKey("releases.id"), nullable=False)
    status = Column(String, nullable=False) # queued|running|success|failed

class DeploymentStatus(Enum):
    QUEUED = 1
    RUNNING = 2
    SUCCESS = 3
    FAILURE = 4