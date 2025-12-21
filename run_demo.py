"""
Run Demo Script
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Now import and run demo
from src.demo import demo_foundation_layer
import asyncio

if __name__ == "__main__":
    asyncio.run(demo_foundation_layer())
