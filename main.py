from database import Base, engine, get_db
from sqlalchemy.orm import Session
from fastapi import FastAPI, Depends, HTTPException
from passlib.context import CryptContext
from schemas import RegisterSchema, LoginSchema, TicketCreate, TicketUpdate
import models
from jose import jwt, JWTError
from datetime import datetime, timedelta
from fastapi.security import OAuth2PasswordBearer
from fastapi import UploadFile, File
import os

app = FastAPI()
Base.metadata.create_all(bind=engine)

#password hashing by using bcrypt hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@app.post("/register")
def register(user: RegisterSchema, db: Session = Depends(get_db)):
    #Checking if user already exists
    existing_user = db.query(models.User).filter(models.User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    #hasing password before it stores in the daatbase
    hashed_password = pwd_context.hash(user.password)

    # if user does not exists create user
    new_user = models.User(
        username=user.username,
        password=hashed_password,
        role=user.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully", "username": new_user.username, "role": new_user.role}

# JWT secret comes from the environment (see .env.example) so it is never
# committed to source control. Generate a real one with:
# python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY = os.getenv("SECRET_KEY")
if SECRET_KEY is None:
    raise RuntimeError(
        "SECRET_KEY is not set. Add it to your .env file (see .env.example)."
    )

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@app.post("/login")
def login(user: LoginSchema, db: Session = Depends(get_db)):
    #Verify username if exists
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    #Verify password if exists
    if not pwd_context.verify(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    #Generation JWT Token
    access_token = create_access_token(data={"sub": db_user.username})

    #Return Access Token
    return {"access_token": access_token, "token_type": "bearer"}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def get_authorized_user(current_user: str, db: Session) -> models.User:
    #Looks up the full user row (needed to check role for permission checks)
    user = db.query(models.User).filter(models.User.username == current_user).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


@app.get("/protected")
def protected_route(current_user: str = Depends(get_current_user)):
    return {"message": f"Hello {current_user}, you have access to this protected route"}

@app.post("/create_ticket")
def create_ticket(ticket: TicketCreate, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):

    new_ticket = models.Ticket(
        ticket_title=ticket.ticket_title,
        description=ticket.description,
        priority=ticket.priority,
        status=ticket.status,
        owner_username=current_user
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return {
        "message": "Ticket created successfully",
        "ticket_id": new_ticket.id,
        "ticket_title": new_ticket.ticket_title,
        "priority": new_ticket.priority,
        "status": new_ticket.status
    }

@app.get("/view_tickets")
def view_tickets(db: Session = Depends(get_db)):
    #Fetch all records
    tickets = db.query(models.Ticket).all()

    #Return message
    return tickets

@app.put("/update_ticket/{id}")
def update_ticket(id: int, updated_ticket: TicketUpdate, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):

    #Verify if ticket exists
    ticket = db.query(models.Ticket).filter(models.Ticket.id == id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    #Only the ticket owner or an Admin can update it
    user = get_authorized_user(current_user, db)
    if ticket.owner_username != current_user and user.role != "Admin":
        raise HTTPException(status_code=403, detail="You don't have permission to update this ticket")

    if updated_ticket.ticket_title is not None:
        ticket.ticket_title = updated_ticket.ticket_title

    if updated_ticket.description is not None:
        ticket.description = updated_ticket.description

    if updated_ticket.priority is not None:
        ticket.priority = updated_ticket.priority

    if updated_ticket.status is not None:
        ticket.status = updated_ticket.status

    
    db.commit()
    db.refresh(ticket)

    return {
        "message": "Ticket updated successfully",
        "ticket_id": ticket.id,
        "ticket_title": ticket.ticket_title,
        "description": ticket.description,
        "priority": ticket.priority,
        "status": ticket.status
    }

@app.delete("/delete_ticket/{id}")
def delete_ticket(id: int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):

    #Verify if ticket exists
    ticket = db.query(models.Ticket).filter(models.Ticket.id == id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found it doesn't exist")

    #Only the ticket owner or an Admin can delete it
    user = get_authorized_user(current_user, db)
    if ticket.owner_username != current_user and user.role != "Admin":
        raise HTTPException(status_code=403, detail="You don't have permission to delete this ticket")

    #Delete record
    db.delete(ticket)

    #save changes
    db.commit()

    return {"message": f"Ticket with id {id} deleted successfully"}

@app.get("/view_tickets_pagination")
def view_tickets_paginated(skip: int = 0, limit: int = 5, db: Session = Depends(get_db)):
    #Fetch records with pagination
    tickets = db.query(models.Ticket).offset(skip).limit(limit).all()

    return tickets

@app.get("/search_ticket")
def search_ticket(ticket_title: str, db: Session = Depends(get_db)):
    results = db.query(models.Ticket).filter(
        models.Ticket.ticket_title.contains(ticket_title)
    ).all()

    if not results:
        return {"message": "No tickets found matching that title"}

    return results

@app.get("/filter_ticket")
def filter_ticket(priority: str = None, status: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Ticket)

    if priority is not None:
        query = query.filter(models.Ticket.priority == priority)

    if status is not None:
        query = query.filter(models.Ticket.status == status)

    results = query.all()

    if not results:
        return {"message": "No tickets found matching that filter"}

    return results

# Create uploads folder if it doesn't already exist
os.makedirs("uploads", exist_ok=True)

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    #os.path.basename strips any directory parts (e.g. "../../etc/passwd")
    #so an uploaded filename can never write outside the uploads folder
    safe_filename = os.path.basename(file.filename)
    file_path = f"uploads/{safe_filename}"

    with open(file_path, "wb") as f:
        f.write(await file.read())

    return {"filename": safe_filename, "message": "File uploaded successfully"}
