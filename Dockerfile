
FROM python:3.12.4-slim

WORKDIR /app

# Prevent Python from creating cache files
ENV PYTHONDONTWRITEBYTECODE=1

# Display application logs immediately
ENV PYTHONUNBUFFERED=1

# Install pinned dependencies
COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

# Copy application source and required data
COPY app.py .
COPY src/ ./src/
COPY data/ ./data/

# Streamlit port
EXPOSE 8501

# Start the dashboard
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
