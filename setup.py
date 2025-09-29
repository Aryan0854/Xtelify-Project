#!/usr/bin/env python3
"""
Setup script for 5G Simulation Framework
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

# Read requirements
def read_requirements(filename):
    with open(filename, 'r') as f:
        return [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="5g-simulation-framework",
    version="1.0.0",
    author="AI Assistant",
    author_email="ai@example.com",
    description="AI-Driven Adaptive Resource Management for 5G Networks",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-repo/5g-simulation-framework",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Communications",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements("requirements.txt"),
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.9",
            "mypy>=0.900",
            "sphinx>=4.0",
        ],
        "gpu": [
            "tensorflow-gpu>=2.8.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "5g-simulate=main:main",
            "5g-web=web_app:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="5g simulation ai reinforcement-learning networking",
    project_urls={
        "Bug Reports": "https://github.com/your-repo/5g-simulation-framework/issues",
        "Source": "https://github.com/your-repo/5g-simulation-framework",
        "Documentation": "https://github.com/your-repo/5g-simulation-framework/wiki",
    },
)