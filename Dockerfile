
# Use an official Python image
FROM python:3.13-slim

# Set the working directory
WORKDIR /app

# Configure the container environment
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV FLASK_HOST=0.0.0.0
ENV FLASK_DEBUG=false
ENV PORT=5000

# Copy and install dependencies
COPY backend/requirements.txt ./backend/requirements.txt

RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy application files
COPY backend ./backend
COPY frontend ./frontend

# Expose Flask port
EXPOSE 5000

# Start the application
CMD ["python", "-m", "backend.app"]
