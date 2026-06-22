# create container with Python 3.13 installed
FROM python:3.13

# set working directoryn where all project files go inside /app
WORKDIR /app

# copy requirements.txt into container
COPY requirements.txt .
 
# to install all the dependencies
RUN pip install -r requirements.txt

# copy all project files
COPY . .

# FastAPI runs on port 8000
EXPOSE 8000

# run FastAPI application automatically.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]