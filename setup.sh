#!/bin/bash

# Movie to Story Converter - Setup Script
# This script helps set up the environment for creating accessible movie stories

set -e

echo "🎬 Movie to Story Converter Setup"
echo "================================="
echo

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is required but not installed."
    echo "Please install Python 3.8+ and try again."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if FFmpeg is available
if ! command -v ffmpeg &> /dev/null; then
    echo "FFmpeg not found. Installing FFmpeg is recommended for audio processing."
    echo "   On macOS: brew install ffmpeg"
    echo "   On Ubuntu: sudo apt install ffmpeg"
    echo "   On other systems: https://ffmpeg.org/download.html"
    echo
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
if command -v pip3 &> /dev/null; then
    pip3 install -r requirements.txt
else
    python3 -m pip install -r requirements.txt
fi

echo
echo "Setup completed successfully!"
echo
echo "Usage:"
echo "  python3 movie_to_story.py your_video.mp4 -o accessibility_story.md"
echo
echo "For development:"
echo "  jupyter notebook movie_scene_analysis_clean.ipynb"
echo
echo "For Docker:"
echo "  docker build -t movie-to-story ."
echo
echo "This tool creates textual stories from movies for blind and visually impaired users."
echo "The output can be read by screen readers to provide rich movie experiences."
