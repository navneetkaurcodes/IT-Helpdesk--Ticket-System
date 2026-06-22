from pydantic import BaseModel
from typing import Optional

#Registration model
class RegisterSchema(BaseModel):
    username: str
    password: str
    role: str 


#Login model
class LoginSchema(BaseModel):
    username: str
    password: str


#Ticket Creation model
class TicketCreate(BaseModel):
    ticket_title: str
    description: Optional[str] = None
    priority: str = "Low"      
    status: str = "Open"     


#Ticket Update model
class TicketUpdate(BaseModel):
    ticket_title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None