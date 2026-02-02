FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY tts_helper.py .
COPY static/ ./static/

# Create audio output directory
RUN mkdir -p static/audio

# Expose port
EXPOSE 3000

# Run the application
CMD ["python", "app.py"]
