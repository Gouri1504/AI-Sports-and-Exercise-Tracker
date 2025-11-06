"""
Google Gemini Integration for Advanced Workout Analysis
Analyzes workout videos and JSON reports to provide AI-powered insights.
"""

import json
import os
import time
from typing import Dict, Any, Optional, List
from pathlib import Path

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from ..utils.logger import LoggerMixin


class GeminiAnalyzer(LoggerMixin):
    """
    Analyzes workout data using Google's Gemini 2.5 Pro model.
    Provides advanced insights, recommendations, and form analysis.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini Analyzer.
        
        Args:
            api_key: Google AI API key. If None, reads from GOOGLE_AI_API_KEY env variable.
        """
        super().__init__()
        
        if not GEMINI_AVAILABLE:
            raise ImportError(
                "google-generativeai not installed. "
                "Install with: pip install google-generativeai"
            )
        
        # Get API key
        self.api_key = api_key or os.getenv('GOOGLE_AI_API_KEY')
        if not self.api_key:
            raise ValueError(
                "Google AI API key not provided. "
                "Set GOOGLE_AI_API_KEY environment variable or pass api_key parameter."
            )
        
        # Configure Gemini
        genai.configure(api_key=self.api_key)
        
        # Initialize model
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.logger.info("Gemini Analyzer initialized successfully")
    
    def analyze_workout_json(
        self,
        json_data: Dict[str, Any],
        custom_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze workout JSON data and provide insights.
        
        Args:
            json_data: Workout analysis JSON data
            custom_prompt: Optional custom prompt to guide analysis
            
        Returns:
            Dictionary containing Gemini's analysis and recommendations
        """
        self.logger.info("Analyzing workout JSON with Gemini")
        
        # Create prompt
        prompt = self._create_json_analysis_prompt(json_data, custom_prompt)
        
        try:
            # Generate response
            response = self.model.generate_content(prompt)
            
            # Parse response
            analysis = {
                'status': 'success',
                'timestamp': time.time(),
                'analysis': response.text,
                'workout_type': json_data.get('workout_type', 'unknown'),
                'total_reps': json_data.get('summary', {}).get('total_reps', 0)
            }
            
            self.logger.info(f"Analysis completed for {analysis['workout_type']}")
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing workout: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': time.time()
            }
    
    def analyze_workout_with_video(
        self,
        video_path: str,
        json_data: Dict[str, Any],
        custom_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze workout using both video and JSON data.
        
        Args:
            video_path: Path to workout video file
            json_data: Workout analysis JSON data
            custom_prompt: Optional custom prompt
            
        Returns:
            Dictionary containing comprehensive analysis
        """
        self.logger.info(f"Analyzing workout with video: {video_path}")
        
        if not os.path.exists(video_path):
            return {
                'status': 'error',
                'error': f"Video file not found: {video_path}",
                'timestamp': time.time()
            }
        
        # Create prompt
        prompt = self._create_video_analysis_prompt(json_data, custom_prompt)
        
        try:
            # Upload video to Gemini
            self.logger.info("Uploading video to Gemini...")
            video_file = genai.upload_file(path=video_path)
            
            # Wait for video processing
            while video_file.state.name == "PROCESSING":
                self.logger.info("Video processing...")
                time.sleep(2)
                video_file = genai.get_file(video_file.name)
            
            if video_file.state.name == "FAILED":
                raise ValueError("Video processing failed")
            
            self.logger.info("Video uploaded successfully")
            
            # Generate response with video
            response = self.model.generate_content([video_file, prompt])
            
            # Parse response
            analysis = {
                'status': 'success',
                'timestamp': time.time(),
                'analysis': response.text,
                'workout_type': json_data.get('workout_type', 'unknown'),
                'total_reps': json_data.get('summary', {}).get('total_reps', 0),
                'video_analyzed': True
            }
            
            self.logger.info("Video analysis completed")
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing video: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': time.time()
            }
    
    def get_personalized_recommendations(
        self,
        json_data: Dict[str, Any],
        user_goals: Optional[str] = None,
        fitness_level: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get personalized workout recommendations.
        
        Args:
            json_data: Workout analysis JSON data
            user_goals: User's fitness goals (e.g., "build strength", "improve form")
            fitness_level: User's fitness level (e.g., "beginner", "intermediate", "advanced")
            
        Returns:
            Dictionary containing personalized recommendations
        """
        self.logger.info("Generating personalized recommendations")
        
        # Create prompt
        prompt = self._create_recommendations_prompt(json_data, user_goals, fitness_level)
        
        try:
            response = self.model.generate_content(prompt)
            
            return {
                'status': 'success',
                'timestamp': time.time(),
                'recommendations': response.text,
                'workout_type': json_data.get('workout_type', 'unknown'),
                'user_goals': user_goals,
                'fitness_level': fitness_level
            }
            
        except Exception as e:
            self.logger.error(f"Error generating recommendations: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': time.time()
            }
    
    def _create_json_analysis_prompt(
        self,
        json_data: Dict[str, Any],
        custom_prompt: Optional[str] = None
    ) -> str:
        """Create analysis prompt for JSON data."""
        
        json_str = json.dumps(json_data, indent=2)
        
        base_prompt = f"""
You are an expert fitness coach analyzing workout performance data.

Here is the workout analysis data in JSON format:

{json_str}

Please provide a comprehensive analysis including:

1. **Overall Performance Summary**
   - Total reps completed (correct vs incorrect)
   - Form accuracy percentage
   - Key strengths observed

2. **Detailed Form Analysis**
   - Common form issues identified
   - Specific reps with problems
   - Body alignment and technique observations

3. **Progression Insights**
   - Performance trends throughout the workout
   - Fatigue indicators (if any)
   - Consistency in form quality

4. **Actionable Recommendations**
   - Top 3 areas for improvement
   - Specific exercises or drills to address issues
   - Tips for better performance

5. **Motivation & Encouragement**
   - Positive aspects to celebrate
   - Realistic next steps

Be specific, constructive, and encouraging in your analysis.
"""
        
        if custom_prompt:
            base_prompt += f"\n\nAdditional Focus:\n{custom_prompt}"
        
        return base_prompt
    
    def _create_video_analysis_prompt(
        self,
        json_data: Dict[str, Any],
        custom_prompt: Optional[str] = None
    ) -> str:
        """Create analysis prompt for video + JSON data."""
        
        json_str = json.dumps(json_data, indent=2)
        
        base_prompt = f"""
You are an expert fitness coach analyzing a workout video.

Here is the automated analysis data:

{json_str}

Please watch the video and provide:

1. **Visual Form Assessment**
   - Body alignment and posture
   - Range of motion quality
   - Tempo and control
   - Any compensations or imbalances

2. **Validation of Automated Analysis**
   - Do you agree with the rep counts?
   - Are the form issues accurately identified?
   - Any issues the system missed?

3. **Advanced Technical Feedback**
   - Muscle engagement observations
   - Breathing patterns (if visible)
   - Movement quality nuances

4. **Personalized Coaching**
   - Specific cues to improve form
   - Progressive overload suggestions
   - Injury prevention tips

Be detailed and reference specific moments in the video when relevant.
"""
        
        if custom_prompt:
            base_prompt += f"\n\nAdditional Focus:\n{custom_prompt}"
        
        return base_prompt
    
    def _create_recommendations_prompt(
        self,
        json_data: Dict[str, Any],
        user_goals: Optional[str],
        fitness_level: Optional[str]
    ) -> str:
        """Create prompt for personalized recommendations."""
        
        json_str = json.dumps(json_data, indent=2)
        
        prompt = f"""
You are a personal fitness coach creating a customized improvement plan.

Workout Data:
{json_str}

User Profile:
- Fitness Level: {fitness_level or 'Not specified'}
- Goals: {user_goals or 'General fitness improvement'}

Please provide:

1. **Personalized Training Plan**
   - Workout frequency recommendation
   - Rep and set targets
   - Progression timeline

2. **Technique Focus Areas**
   - Prioritized list of form corrections
   - Step-by-step improvement approach
   - Checkpoints for self-assessment

3. **Supplementary Exercises**
   - Exercises to strengthen weak points
   - Mobility/flexibility work needed
   - Warm-up and cool-down recommendations

4. **Goal-Specific Guidance**
   - How to align training with user's goals
   - Expected timeline for improvement
   - Metrics to track progress

Make recommendations realistic and tailored to the user's fitness level.
"""
        
        return prompt


def test_gemini_connection(api_key: str) -> bool:
    """
    Test Gemini API connection.
    
    Args:
        api_key: Google AI API key
        
    Returns:
        True if connection successful, False otherwise
    """
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        response = model.generate_content("Hello! This is a test.")
        return True
    except Exception as e:
        print(f"Connection test failed: {str(e)}")
        return False

