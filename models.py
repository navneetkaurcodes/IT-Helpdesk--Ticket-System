# imports
from sqlalchemy import Column, Integer, String, ForeignKey
from database import Base

# User account model (registration, login, role-based access)
class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)

    username = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, nullable=False)  # e.g. Admin, Employee, Support Engineer


# Ticket model (the actual support tickets raised by users)
class Ticket(Base):

    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, autoincrement=True)

    ticket_title = Column(String)
    description = Column(String)
    priority = Column(String, default="Low")
    status = Column(String, default="Open")

    owner_username = Column(String, ForeignKey("users.username"))
