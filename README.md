# Movie to Story Converter for Accessibility 🎬➡️📖

**Making movies accessible to blind and visually impaired users through AI-powered synchronized storytelling.**

This tool converts movies into detailed, synchronized textual stories that can be read by screen readers, providing blind and visually impaired users with rich, descriptive narratives of visual content combined with precise audio transcription.

## 🎯 Mission

To bridge the accessibility gap in entertainment by transforming visual media into comprehensive textual experiences. Our goal is to ensure that blind and visually impaired individuals can fully experience movies through detailed, synchronized descriptions that capture both visual scenes and audio content with precise timing.

## ✨ Features

- **AI Visual Analysis**: Uses Qwen2.5-VL to generate detailed descriptions of visual scenes
- **Word-Level Audio Transcription**: Precise timing using OpenAI Whisper with sub-second accuracy
- **Synchronized Timeline**: Combines visual and audio elements with exact timestamps
- **Screen Reader Optimized**: Output formatted specifically for accessibility tools
- **Multiple Output Formats**: Markdown and plain text for various accessibility needs
- **Production Ready**: Standalone Python program with Docker support

## 🚀 Quick Start

### Option 1: Using Python Directly

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the converter:**
   ```bash
   python movie_to_story.py your_movie.mp4 -o accessible_story.md
   ```

### Option 2: Using Docker

1. **Build the container:**
   ```bash
   docker build -t movie-to-story .
   ```

2. **Run with your video:**
   ```bash
   docker run -v /path/to/videos:/app/videos -v /path/to/output:/app/stories \
     movie-to-story python movie_to_story.py /app/videos/your_movie.mp4 -o /app/stories/story.md
   ```

### Option 3: Using Jupyter Notebook (Development)

1. **Open the notebook:**
## 🛠️ Installation Requirements

### System Dependencies
- Python 3.8+
- FFmpeg (for audio extraction)
- CUDA (optional, for GPU acceleration)

### Python Dependencies
- `torch>=2.0.0` - PyTorch for AI models
- `transformers>=4.54.1` - Hugging Face transformers
- `qwen-vl-utils` - Qwen vision utilities
- `openai-whisper` - Audio transcription
- `opencv-python` - Video processing
- `Pillow` - Image processing

## 📋 Usage Examples

### Basic Usage
```bash
python movie_to_story.py movie.mp4 -o story.md
```

### With Specific Whisper Model
```bash
python movie_to_story.py movie.mp4 -o story.md --model medium
```

### Force CPU Usage
```bash
python movie_to_story.py movie.mp4 -o story.md --device cpu
```

### Help
```bash
python movie_to_story.py --help
```

## 📖 Output Format

The generated stories include:

1. **Metadata**: Duration, language detection
2. **Synchronized Timeline**: Visual scenes and audio phrases with precise timestamps
3. **Visual Descriptions**: AI-generated scene descriptions optimized for accessibility
4. **Audio Transcription**: Word-level timing with duration information
5. **Complete Transcript**: Full audio content for reference

Example output structure:
```markdown
# Movie Accessibility Story
*AI-generated synchronized visual and audio description for screen readers*

**Duration:** 45.2 seconds
**Language:** english

## Synchronized Timeline

**Visual at 0:00:02 (2.0s):**
A person in a blue shirt stands in a kitchen, opening a refrigerator door with natural lighting from a window.

**Audio at 0:00:02 (2.1s, 1.5s duration):**
"Good morning, let's see"

**Visual at 0:00:05 (5.0s):**
Close-up view of hands reaching for items inside the refrigerator, various food containers visible on shelves.
```

## 🎯 Accessibility Features

### Screen Reader Optimization
- Clear heading structure for easy navigation
- Descriptive timestamps for temporal awareness  
- Formatted content blocks for better parsing
- No visual-only formatting dependencies

### Timing Precision
- Word-level audio timestamps (sub-second accuracy)
- Visual scene synchronization
- Duration information for pacing
- Timeline-based narrative structure

### Content Quality
- Detailed visual descriptions focusing on:
  - People and their actions
  - Environmental settings
  - Object interactions
  - Emotional expressions
  - Visual transitions

## 🔧 Configuration

### Whisper Model Sizes
- `tiny`: Fastest, least accurate
- `base`: Good balance (default)
- `small`: Better accuracy
- `medium`: High accuracy
- `large`: Best accuracy, slowest

### Device Options
- `auto`: Automatically detect CUDA/CPU
- `cuda`: Force GPU usage (requires CUDA)
- `cpu`: Force CPU usage

## 🐳 Docker Usage

### Building
```bash
docker build -t movie-to-story .
```

### Running with Volume Mounts
```bash
# Mount your video directory and output directory
docker run -v /your/videos:/app/videos -v /your/output:/app/stories \
  movie-to-story python movie_to_story.py /app/videos/movie.mp4 -o /app/stories/story.md
```

### Interactive Mode
```bash
docker run -it -v /your/videos:/app/videos -v /your/output:/app/stories \
  movie-to-story bash
```

## 🔍 How It Works

1. **Video Analysis**: Extracts keyframes at strategic timestamps
2. **AI Visual Processing**: Qwen2.5-VL analyzes each frame for detailed descriptions
3. **Audio Extraction**: FFmpeg extracts audio stream from video
4. **Speech Recognition**: Whisper transcribes with word-level timestamps
5. **Synchronization**: Combines visual and audio elements on timeline
6. **Story Generation**: Creates formatted, accessible narrative

## 📊 Performance

- **Processing Speed**: ~1-2x real-time for basic model
- **Memory Usage**: 2-4GB RAM (varies by model size)
- **GPU Acceleration**: Significant speedup with CUDA
- **Output Quality**: Production-ready accessibility content

## 🤝 Contributing

This project aims to improve accessibility in entertainment. Contributions welcome for:

- Enhanced visual description algorithms
- Better timeline synchronization
- Additional output formats
- Screen reader testing and feedback
- Performance optimizations
- Accessibility feature requests

## 📞 Support & Feedback

For accessibility feedback, feature requests, or technical support, please open an issue with:
- Your use case (screen reader, assistive technology)
- Sample output that could be improved
- Specific accessibility needs
- Technical environment details

## 🔗 Related Projects

- [Qwen2.5-VL](https://github.com/QwenLM/Qwen2.5-VL) - Vision-language model
- [OpenAI Whisper](https://github.com/openai/whisper) - Speech recognition
- [FFmpeg](https://ffmpeg.org/) - Media processing

## 📄 License

MIT License - Feel free to use, modify, and distribute for accessibility purposes.

---

**Together, we can make entertainment accessible to everyone.** 🌟

*This tool represents a step toward inclusive technology that ensures visual content can be experienced by all users, regardless of visual ability.*

- [Qwen2.5-VL](https://github.com/QwenLM/Qwen2.5-VL) by Alibaba Cloud
- [Transformers](https://github.com/huggingface/transformers) by Hugging Face
