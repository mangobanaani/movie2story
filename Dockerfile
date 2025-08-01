FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY movie_to_story.py .

# Create directories for input/output
RUN mkdir -p /app/videos /app/stories

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV TRANSFORMERS_CACHE=/app/cache
ENV HF_HOME=/app/cache

# Create cache directory
RUN mkdir -p /app/cache

# Make the script executable
RUN chmod +x movie_to_story.py

# Default command
CMD ["python", "movie_to_story.py", "--help"]

# Usage instructions in the image
LABEL maintainer="AI Assistant" \
      description="Movie to Story Converter for Accessibility" \
      usage="docker run -v /path/to/videos:/app/videos -v /path/to/output:/app/stories movie-to-story python movie_to_story.py /app/videos/input.mp4 -o /app/stories/output.md"
