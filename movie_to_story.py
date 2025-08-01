#!/usr/bin/env python3
"""
Movie to Story Converter
========================

A tool to convert movies into synchronized textual stories for accessibility.
Combines AI visual analysis with audio transcription to create detailed,
timestamp-synchronized narratives suitable for screen readers.

Designed for blind and visually impaired users to experience movies
through rich textual descriptions.

Author: AI Assistant
License: GPLv3
"""

import os
import sys
import argparse
import subprocess
from datetime import timedelta
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image
import torch
from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
from qwen_vl_utils import process_vision_info
import whisper
import warnings

warnings.filterwarnings('ignore')


class MovieToStoryConverter:
    """Convert movies to synchronized textual stories for accessibility."""
    
    def __init__(self, model_size: str = "base", device: Optional[str] = None):
        """
        Initialize the converter.
        
        Args:
            model_size: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
            device: Device to use ('cuda', 'cpu', or None for auto-detection)
        """
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model_size = model_size
        self.vision_model = None
        self.vision_processor = None
        self.whisper_model = None
        
    def load_models(self) -> None:
        """Load all required AI models."""
        print("Loading AI models...")
        
        # Load Qwen2.5-VL for visual analysis
        print(f"Loading Qwen2.5-VL model on {self.device}...")
        self.vision_model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
            "Qwen/Qwen2.5-VL-3B-Instruct", 
            torch_dtype="auto", 
            device_map="auto"
        )
        self.vision_processor = AutoProcessor.from_pretrained("Qwen/Qwen2.5-VL-3B-Instruct")
        
        # Load Whisper for audio transcription
        print(f"Loading Whisper {self.model_size} model...")
        self.whisper_model = whisper.load_model(self.model_size)
        
        print("All models loaded successfully!")
    
    def get_video_info(self, video_path: str) -> Dict[str, float]:
        """Get basic video information."""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps
        cap.release()
        
        return {
            'fps': fps,
            'frame_count': frame_count,
            'duration': duration
        }
    
    def extract_audio_with_timestamps(self, video_path: str) -> Dict:
        """Extract and transcribe audio with word-level timestamps."""
        audio_path = "temp_audio.wav"
        
        try:
            # Extract audio using ffmpeg
            cmd = [
                "ffmpeg", "-i", video_path, 
                "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1", "-y",
                audio_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                raise RuntimeError(f"FFmpeg error: {result.stderr}")
            
            # Transcribe with word-level timestamps
            result = self.whisper_model.transcribe(audio_path, word_timestamps=True)
            
            # Extract word-level data
            word_segments = []
            for segment in result.get('segments', []):
                if 'words' in segment:
                    for word_info in segment['words']:
                        word_segments.append({
                            'word': word_info.get('word', '').strip(),
                            'start': word_info.get('start', 0),
                            'end': word_info.get('end', 0),
                            'probability': word_info.get('probability', 0)
                        })
            
            return {
                'transcription': result['text'].strip(),
                'segments': result.get('segments', []),
                'words': word_segments,
                'language': result.get('language', 'unknown')
            }
            
        finally:
            # Clean up temporary audio file
            if os.path.exists(audio_path):
                os.remove(audio_path)
    
    def extract_keyframes_at_timestamps(self, video_path: str, timestamps: List[float]) -> List[Tuple[float, Image.Image]]:
        """Extract keyframes from video at specific timestamps."""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return []
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        keyframes = []
        
        for timestamp in timestamps:
            frame_number = int(timestamp * fps)
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            
            ret, frame = cap.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_pil = Image.fromarray(frame_rgb)
                keyframes.append((timestamp, frame_pil))
        
        cap.release()
        return keyframes
    
    def analyze_keyframe(self, image: Image.Image, timestamp: float) -> str:
        """Analyze a keyframe using Qwen2.5-VL."""
        try:
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "image", "image": image},
                        {
                            "type": "text", 
                            "text": f"Describe what is happening in this scene at {timestamp:.1f} seconds. "
                                   f"Focus on visual elements, people, actions, and setting visible at this moment. "
                                   f"Be descriptive for accessibility purposes."
                        },
                    ],
                }
            ]

            text = self.vision_processor.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            image_inputs, video_inputs = process_vision_info(messages)
            inputs = self.vision_processor(
                text=[text],
                images=image_inputs,
                videos=video_inputs,
                padding=True,
                return_tensors="pt",
            )
            inputs = inputs.to(self.vision_model.device)

            generated_ids = self.vision_model.generate(**inputs, max_new_tokens=128)
            generated_ids_trimmed = [
                out_ids[len(in_ids) :] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
            ]
            output_text = self.vision_processor.batch_decode(
                generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
            )
            
            return output_text[0].strip() if output_text[0].strip() else "No description generated."
            
        except Exception as e:
            return f"Error analyzing frame: {str(e)}"
    
    def create_synchronized_story(self, video_info: Dict, audio_analysis: Dict, visual_analyses: List[Dict]) -> str:
        """Create the final synchronized story."""
        story_parts = []
        
        # Title and metadata
        story_parts.append("# Movie Accessibility Story")
        story_parts.append("*AI-generated synchronized visual and audio description for screen readers*")
        story_parts.append("")
        story_parts.append(f"**Duration:** {video_info['duration']:.1f} seconds")
        story_parts.append(f"**Language:** {audio_analysis.get('language', 'unknown')}")
        story_parts.append("")
        
        # Create timeline entries
        timeline_entries = []
        
        # Add visual entries
        for visual in visual_analyses:
            timeline_entries.append({
                'timestamp': visual['timestamp'],
                'type': 'visual',
                'content': visual['description'],
                'time_formatted': str(timedelta(seconds=int(visual['timestamp'])))
            })
        
        # Add audio phrase entries
        words = audio_analysis.get('words', [])
        if words:
            # Group words into meaningful phrases
            phrase_groups = []
            current_phrase = []
            current_start = None
            
            for word_info in words:
                word = word_info['word'].strip()
                start = word_info['start']
                end = word_info['end']
                
                if current_start is None:
                    current_start = start
                
                current_phrase.append(word)
                
                # Create phrase breaks
                is_phrase_end = (
                    word.endswith(('.', ',', '!', '?', ':')) or 
                    len(current_phrase) >= 4 or
                    (len(current_phrase) >= 2 and start - current_start > 2.0)
                )
                
                if is_phrase_end or word_info == words[-1]:
                    phrase_text = ' '.join(current_phrase).strip()
                    if phrase_text:
                        phrase_groups.append({
                            'timestamp': current_start,
                            'type': 'audio',
                            'content': phrase_text,
                            'time_formatted': str(timedelta(seconds=int(current_start))),
                            'duration': end - current_start
                        })
                    
                    current_phrase = []
                    current_start = None
            
            timeline_entries.extend(phrase_groups)
        
        # Sort by timestamp and create narrative
        timeline_entries.sort(key=lambda x: x['timestamp'])
        
        story_parts.append("## Synchronized Timeline")
        story_parts.append("*Visual scenes and audio synchronized for accessibility*")
        story_parts.append("")
        
        for entry in timeline_entries:
            timestamp = entry['timestamp']
            time_formatted = entry['time_formatted']
            content = entry['content']
            entry_type = entry['type']
            
            if entry_type == 'visual':
                story_parts.append(f"**Visual at {time_formatted} ({timestamp:.1f}s):**")
                story_parts.append(content)
                story_parts.append("")
            elif entry_type == 'audio':
                duration = entry.get('duration', 0)
                story_parts.append(f"**Audio at {time_formatted} ({timestamp:.1f}s, {duration:.1f}s duration):**")
                story_parts.append(f'"{content}"')
                story_parts.append("")
        
        # Add complete transcript
        if audio_analysis.get('transcription'):
            story_parts.append("## Complete Audio Transcript")
            story_parts.append(audio_analysis['transcription'])
            story_parts.append("")
        
        return "\n".join(story_parts)
    
    def process_movie(self, video_path: str, output_path: str) -> None:
        """Process a movie file and create accessibility story."""
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")
        
        print(f"Processing movie: {video_path}")
        
        # Load models if not already loaded
        if self.vision_model is None:
            self.load_models()
        
        # Get video information
        video_info = self.get_video_info(video_path)
        print(f"Video duration: {video_info['duration']:.1f}s")
        
        # Extract and transcribe audio
        print("Extracting and transcribing audio...")
        audio_analysis = self.extract_audio_with_timestamps(video_path)
        print(f"Transcription: {audio_analysis['transcription']}")
        
        # Determine visual analysis timestamps
        timestamps = []
        words = audio_analysis.get('words', [])
        
        if words:
            # Use audio-guided timestamps
            for word_info in words[::3]:  # Every 3rd word for efficiency
                timestamps.append(word_info['start'])
        
        # Add regular intervals for visual coverage
        regular_timestamps = [i * 2.0 for i in range(int(video_info['duration'] // 2) + 1)]
        timestamps.extend(regular_timestamps)
        
        # Remove duplicates and sort
        timestamps = sorted(list(set(timestamps)))
        timestamps = [t for t in timestamps if t <= video_info['duration']]
        
        # Extract and analyze keyframes
        print(f"Analyzing {len(timestamps)} visual scenes...")
        keyframes = self.extract_keyframes_at_timestamps(video_path, timestamps)
        
        visual_analyses = []
        for i, (timestamp, image) in enumerate(keyframes):
            print(f"Analyzing scene {i+1}/{len(keyframes)} at {timestamp:.1f}s...")
            description = self.analyze_keyframe(image, timestamp)
            visual_analyses.append({
                'timestamp': timestamp,
                'description': description
            })
        
        # Create synchronized story
        print("Creating synchronized accessibility story...")
        story = self.create_synchronized_story(video_info, audio_analysis, visual_analyses)
        
        # Save to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(story)
        
        print(f"Accessibility story saved to: {output_path}")


def main():
    """Main entry point for command-line usage."""
    parser = argparse.ArgumentParser(
        description="Convert movies to synchronized textual stories for accessibility",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python movie_to_story.py input.mp4 -o story.md
    python movie_to_story.py movie.mp4 -o output.txt --model medium
    python movie_to_story.py video.mp4 -o story.md --device cuda
        """
    )
    
    parser.add_argument("input", help="Input video file path")
    parser.add_argument("-o", "--output", required=True, help="Output story file path")
    parser.add_argument("--model", choices=['tiny', 'base', 'small', 'medium', 'large'], 
                       default='base', help="Whisper model size (default: base)")
    parser.add_argument("--device", choices=['cuda', 'cpu'], help="Device to use (auto-detected if not specified)")
    
    args = parser.parse_args()
    
    try:
        converter = MovieToStoryConverter(model_size=args.model, device=args.device)
        converter.process_movie(args.input, args.output)
        print("\nMovie successfully converted to accessibility story!")
        print(f"Story saved to: {args.output}")
        print("\nThis story can now be read by screen readers to help blind and visually impaired users experience the movie.")
        
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
