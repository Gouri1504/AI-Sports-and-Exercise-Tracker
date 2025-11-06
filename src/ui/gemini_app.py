"""
Streamlit UI for Gemini-powered Workout Analysis
Allows users to upload videos and get AI-powered insights.
"""

import streamlit as st
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

from ..integrations.gemini_analyzer import GeminiAnalyzer, GEMINI_AVAILABLE
from ..utils.logger import get_logger


logger = get_logger(__name__)


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'gemini_analyzer' not in st.session_state:
        st.session_state.gemini_analyzer = None
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None
    if 'api_key_set' not in st.session_state:
        st.session_state.api_key_set = False


def main():
    """Main Streamlit application for Gemini Analysis."""
    st.set_page_config(
        page_title="AI Workout Coach (Gemini)",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    initialize_session_state()
    
    # Header
    st.title("🤖 AI Workout Coach")
    st.markdown("**Powered by Google Gemini 2.5 Pro**")
    st.markdown("---")
    
    # Check if Gemini is available
    if not GEMINI_AVAILABLE:
        st.error(
            "⚠️ Google Generative AI library not installed!\n\n"
            "Please install it: `pip install google-generativeai`"
        )
        return
    
    # Sidebar - API Key Configuration
    with st.sidebar:
        st.header("🔐 Configuration")
        
        api_key = st.text_input(
            "Google AI API Key",
            type="password",
            help="Get your API key from: https://makersuite.google.com/app/apikey"
        )
        
        if st.button("Connect to Gemini"):
            if api_key:
                try:
                    st.session_state.gemini_analyzer = GeminiAnalyzer(api_key=api_key)
                    st.session_state.api_key_set = True
                    st.success("✅ Connected to Gemini!")
                    logger.info("Gemini API connected successfully")
                except Exception as e:
                    st.error(f"❌ Connection failed: {str(e)}")
                    logger.error(f"Gemini connection failed: {str(e)}")
            else:
                st.warning("Please enter your API key")
        
        if st.session_state.api_key_set:
            st.success("🟢 API Connected")
        else:
            st.info("🔴 Not Connected")
        
        st.markdown("---")
        st.markdown("### 📚 Quick Links")
        st.markdown("- [Get API Key](https://makersuite.google.com/app/apikey)")
        st.markdown("- [Gemini Docs](https://ai.google.dev/docs)")
    
    # Main content
    if not st.session_state.api_key_set:
        st.info("👈 Please configure your Google AI API key in the sidebar to get started.")
        
        with st.expander("ℹ️ How to get an API key"):
            st.markdown("""
            1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
            2. Sign in with your Google account
            3. Click "Create API Key"
            4. Copy the key and paste it in the sidebar
            5. Click "Connect to Gemini"
            """)
        return
    
    # Analysis options
    st.header("📊 Analysis Options")
    
    analysis_mode = st.radio(
        "Choose analysis mode:",
        ["JSON Analysis Only", "Video + JSON Analysis (Comprehensive)"],
        help="Video analysis provides more detailed insights but takes longer"
    )
    
    # File uploaders
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📄 Upload JSON Report")
        json_file = st.file_uploader(
            "Upload workout analysis JSON",
            type=['json'],
            help="Upload the JSON report generated from your workout analysis"
        )
    
    with col2:
        if analysis_mode == "Video + JSON Analysis (Comprehensive)":
            st.subheader("🎥 Upload Video")
            video_file = st.file_uploader(
                "Upload workout video",
                type=['mp4', 'avi', 'mov'],
                help="Upload the workout video for comprehensive analysis"
            )
        else:
            video_file = None
    
    # Custom prompt
    st.subheader("✍️ Custom Analysis Focus (Optional)")
    custom_prompt = st.text_area(
        "Add specific questions or areas you want the AI to focus on:",
        placeholder="e.g., Focus on my elbow position and shoulder alignment...",
        height=100
    )
    
    # User profile for recommendations
    with st.expander("👤 User Profile (for personalized recommendations)"):
        col1, col2 = st.columns(2)
        
        with col1:
            fitness_level = st.selectbox(
                "Fitness Level",
                ["Beginner", "Intermediate", "Advanced"],
                help="Your current fitness level"
            )
        
        with col2:
            user_goals = st.text_input(
                "Your Goals",
                placeholder="e.g., Build strength, Improve form...",
                help="What are you trying to achieve?"
            )
    
    # Analyze button
    if st.button("🚀 Analyze with Gemini", type="primary"):
        if not json_file:
            st.warning("Please upload a JSON report")
            return
        
        if analysis_mode == "Video + JSON Analysis (Comprehensive)" and not video_file:
            st.warning("Please upload a video for comprehensive analysis")
            return
        
        # Load JSON data
        try:
            json_data = json.load(json_file)
        except Exception as e:
            st.error(f"Error loading JSON: {str(e)}")
            return
        
        # Show progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            analyzer = st.session_state.gemini_analyzer
            
            # Perform analysis
            if analysis_mode == "Video + JSON Analysis (Comprehensive)":
                status_text.text("📤 Uploading video...")
                progress_bar.progress(25)
                
                # Save video to temp file
                with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
                    tmp_file.write(video_file.read())
                    video_path = tmp_file.name
                
                status_text.text("🤖 Analyzing video with Gemini...")
                progress_bar.progress(50)
                
                result = analyzer.analyze_workout_with_video(
                    video_path=video_path,
                    json_data=json_data,
                    custom_prompt=custom_prompt if custom_prompt else None
                )
                
                # Clean up temp file
                os.unlink(video_path)
            else:
                status_text.text("🤖 Analyzing data with Gemini...")
                progress_bar.progress(50)
                
                result = analyzer.analyze_workout_json(
                    json_data=json_data,
                    custom_prompt=custom_prompt if custom_prompt else None
                )
            
            progress_bar.progress(75)
            
            # Get recommendations if user profile provided
            if user_goals or fitness_level:
                status_text.text("💡 Generating personalized recommendations...")
                
                recommendations = analyzer.get_personalized_recommendations(
                    json_data=json_data,
                    user_goals=user_goals if user_goals else None,
                    fitness_level=fitness_level
                )
                
                result['recommendations'] = recommendations.get('recommendations', '')
            
            progress_bar.progress(100)
            status_text.text("✅ Analysis complete!")
            
            st.session_state.analysis_result = result
            
        except Exception as e:
            st.error(f"❌ Analysis failed: {str(e)}")
            logger.error(f"Analysis error: {str(e)}")
            return
    
    # Display results
    if st.session_state.analysis_result:
        st.markdown("---")
        st.header("📋 Analysis Results")
        
        result = st.session_state.analysis_result
        
        if result.get('status') == 'success':
            # Summary
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Workout Type", result.get('workout_type', 'Unknown').title())
            
            with col2:
                st.metric("Total Reps", result.get('total_reps', 0))
            
            with col3:
                st.metric("Analysis Type", "Video + JSON" if result.get('video_analyzed') else "JSON Only")
            
            # Main analysis
            st.subheader("🔍 AI Analysis")
            st.markdown(result.get('analysis', 'No analysis available'))
            
            # Recommendations
            if 'recommendations' in result:
                st.markdown("---")
                st.subheader("💡 Personalized Recommendations")
                st.markdown(result.get('recommendations', ''))
            
            # Download button
            st.markdown("---")
            
            # Save full report
            full_report = {
                'timestamp': datetime.now().isoformat(),
                'analysis_mode': analysis_mode,
                'workout_type': result.get('workout_type'),
                'total_reps': result.get('total_reps'),
                'analysis': result.get('analysis'),
                'recommendations': result.get('recommendations', None)
            }
            
            report_json = json.dumps(full_report, indent=2)
            
            st.download_button(
                label="📥 Download Full Report",
                data=report_json,
                file_name=f"gemini_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        else:
            st.error(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")


if __name__ == "__main__":
    main()

