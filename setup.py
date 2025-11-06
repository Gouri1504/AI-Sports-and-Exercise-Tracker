"""
Setup configuration for AI Sports & Exercise Tracker
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "PROJECT_STRUCTURE.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

setup(
    name="ai-sports-tracker",
    version="2.0.0",
    description="AI-powered sports and exercise tracking system",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="AI Exercise Tracker Team",
    python_requires=">=3.8",
    packages=find_packages(),
    install_requires=[
        "tensorflow>=2.15.0",
        "tensorflow-hub>=0.15.0",
        "opencv-python>=4.8.1",
        "numpy>=1.24.3",
        "streamlit>=1.28.0",
        "pillow>=10.1.0",
    ],
    entry_points={
        "console_scripts": [
            "ai-sports-tracker=main:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Healthcare Industry",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
)

