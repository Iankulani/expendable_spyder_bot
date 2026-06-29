#!/usr/bin/env python3
"""
EXPENDABLE_SPYDER_BOT Setup Script
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="expendable-spyder-bot",
    version="3.0.0",
    author="Ian Carter Kulani",
    description="Advanced Cybersecurity Command & Control Platform",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/expendable-spyder-bot",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Information Technology",
        "Topic :: Security",
    ],
    python_requires=">=3.7",
    install_requires=[
        "requests>=2.28.0",
        "psutil>=5.9.0",
        "colorama>=0.4.6",
        "cryptography>=3.4.8",
        "paramiko>=2.9.0",
        "pynput>=1.7.0",
        "discord.py>=2.0.0",
        "telethon>=1.24.0",
        "slack-sdk>=3.21.0",
        "Flask>=2.2.0",
        "flask-socketio>=5.3.0",
        "flask-cors>=3.0.0",
        "scapy>=2.4.5",
        "beautifulsoup4>=4.11.0",
        "python-whois>=0.7.0",
        "qrcode>=7.3.0",
        "pyshorteners>=1.0.0",
        "matplotlib>=3.5.0",
        "seaborn>=0.11.0",
        "numpy>=1.23.0",
        "reportlab>=3.6.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=0.950",
        ],
        "full": [
            "google-api-python-client>=2.0.0",
            "selenium>=4.8.0",
            "pywhatkit>=5.4.0",
            "aiohttp>=3.8.0",
            "websocket-client>=1.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "expendable-spyder-bot=expendable_spyder_bot:main",
        ],
    },
)