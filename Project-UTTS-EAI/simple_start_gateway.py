"""
Simple script to start API Gateway with minimal output
"""
import os
import sys
import subprocess

print("Starting API Gateway...")
print()

# Change to project directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Start API Gateway
try:
    process = subprocess.run(
        [sys.executable, 'api_gateway/app.py'],
        cwd=os.getcwd()
    )
except KeyboardInterrupt:
    print("\nStopped by user")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

