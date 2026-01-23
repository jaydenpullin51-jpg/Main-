from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import DATABASE_URL

Base = declarative_base()

class Prospect(Base):
    __tablename__ = 'prospects'

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    platform = Column(String, nullable=False)  # instagram, twitter, etc.
    full_name = Column(String)
    bio = Column(String)

    # Metrics
    follower_count = Column(Integer)
    following_count = Column(Integer)
    post_count = Column(Integer)
    posts_per_week = Column(Float)
    engagement_rate = Column(Float)

    # Classification
    category = Column(String)  # influencer, coach, ecom
    is_verified = Column(Boolean, default=False)
    is_business_account = Column(Boolean, default=False)

    # Priority
    follows_priority_accounts = Column(JSON)  # List of priority accounts they follow
    priority_score = Column(Integer, default=0)

    # Contact
    email = Column(String)
    website = Column(String)

    # Metadata
    profile_url = Column(String)
    profile_picture_url = Column(String)
    discovered_date = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Status
    contacted = Column(Boolean, default=False)
    contacted_date = Column(DateTime)
    status = Column(String, default='new')  # new, contacted, interested, qualified, not_interested
    notes = Column(String)

    def __repr__(self):
        return f"<Prospect(username='{self.username}', platform='{self.platform}', score={self.priority_score})>"

class SearchLog(Base):
    __tablename__ = 'search_logs'

    id = Column(Integer, primary_key=True)
    platform = Column(String)
    search_query = Column(String)
    results_found = Column(Integer)
    search_date = Column(DateTime, default=datetime.utcnow)
    parameters = Column(JSON)

# Database initialization
engine = create_engine(DATABASE_URL)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def get_session():
    return Session()
