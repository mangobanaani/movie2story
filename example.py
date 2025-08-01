#!/usr/bin/env python3
"""
Example usage of the Movie to Story Converter for accessibility.

This script demonstrates how to use the converter programmatically
to create accessible stories from video files.
"""

import os
import sys
from movie_to_story import MovieToStoryConverter

def main():
    """Example usage of the converter."""
    
    # Example with any video file
    import sys
    if len(sys.argv) > 1:
        test_video = sys.argv[1]
    else:
        test_video = "testmovie.mp4"  # Default example
    
    if not os.path.exists(test_video):
        print(f"❌ Video file '{test_video}' not found.")
        print("Usage: python3 example.py [video_file.mp4]")
        print("Or place a video file named 'testmovie.mp4' in this directory.")
        return
    
    print("🎬 Movie to Story Converter - Example")
    print("=====================================")
    print(f"Processing: {test_video}")
    print()
    
    try:
        # Initialize converter
        converter = MovieToStoryConverter(model_size="base")
        
        # Process the movie
        output_file = f"accessibility_story_{os.path.splitext(os.path.basename(test_video))[0]}.md"
        converter.process_movie(test_video, output_file)
        
        print()
        print("✅ Example completed successfully!")
        print(f"📖 Accessibility story saved to: {output_file}")
        print()
        print("This story is now ready to be read by screen readers.")
        print("It provides synchronized visual and audio descriptions")
        print("to help blind and visually impaired users experience the movie.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print()
        print("Troubleshooting:")
        print("1. Ensure all dependencies are installed: pip install -r requirements.txt")
        print("2. Check that FFmpeg is installed for audio processing")
        print("3. Verify the video file is in a supported format (MP4, AVI, MOV)")

if __name__ == "__main__":
    main()
