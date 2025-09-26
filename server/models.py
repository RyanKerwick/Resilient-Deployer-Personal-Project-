from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .db import Base

class Release(Base):
    __tablename__ = "releases"
    id = Column(Integer, primary_key=True)
    version = Column(String, unique=True, nullable=False)
    artifact_path = Column(String, nullable=False)
    sha256 = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    notes = Column(Text, nullable=True)

class Channel(Base):
    __tablename__ = "channels"
    name = Column(String, primary_key=True)
    release_id = Column(Integer, ForeignKey("releases.id"), nullable=True)
    release = relationship("Release")

class Node(Base):
    __tablename__ = "nodes"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    channel = Column(String, ForeignKey("channels.name"), nullable=False)
    current_version = Column(String, nullable=True)
    last_seen_at = Column(DateTime, server_default=func.now())
    status = Column(String, default="UNKNOWN")

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    type = Column(String, nullable=False)
    details_json = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

class DeployReport(Base):
    __tablename__ = "deploy_reports"
    id = Column(Integer, primary_key=True)
    node_id = Column(String, ForeignKey("nodes.id"))
    version = Column(String, nullable=False)
    outcome = Column(String, nullable=False)  # "OK" or "FAIL"
    latency_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    error_text = Column(Text, nullable=True)
