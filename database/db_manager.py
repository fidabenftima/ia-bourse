from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base

class DatabaseManager:
    def __init__(self, connection_string: str = None):
        self.connection_string = connection_string
        self.engine = None
        self.Session = None
    
    def initialize(self, connection_string: str):
        """Initialize database connection"""
        self.connection_string = connection_string
        self.engine = create_engine(connection_string)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    def get_session(self):
        """Get database session"""
        if self.Session is None:
            raise Exception("Database not initialized")
        return self.Session()