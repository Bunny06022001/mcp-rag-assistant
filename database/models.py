from sqlalchemy import Column,Integer,String,Text
from database.db import Base

class Savedjob(Base):
    __tablename__ = "saved_jobs"
    id = Column(Integer, primary_key=True, index=True)

    title = Column(String, nullable=False)

    company = Column(String, nullable=False)

    url = Column(String, nullable=False)

class ParentChunk(Base):

    __tablename__ = "parent_chunks"

    parent_id = Column(
        String,
        primary_key=True
    )

    doc_id = Column(
        String,
        nullable=False
    )

    source = Column(
        String,
        nullable=False
    )

    text = Column(
        Text,
        nullable=False
    )