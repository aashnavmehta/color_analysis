#!/usr/bin/env python3
"""
Startup script for Color Analysis System
Runs both the Flask API backend and serves the React frontend
"""

import subprocess
import sys
import os
import time
import webbrowser
from threading import Thread

def run_api_server():
    """Run the Flask API server"""
    print("🚀 Starting Flask API server...")
    try:
        subprocess.run([
            sys.executable, "color_analysis_api.py"
        ], cwd=os.path.dirname(os.path.abspath(__file__)))
    except KeyboardInterrupt:
        print("\n🛑 API server stopped")

def run_frontend_server():
    """Run the frontend server"""
    print("🌐 Starting frontend server...")
    try:
        subprocess.run([
            sys.executable, "-m", "http.server", "8080"
        ], cwd=os.path.dirname(os.path.abspath(__file__)))
    except KeyboardInterrupt:
        print("\n🛑 Frontend server stopped")

def main():
    print("🎨 Color Analysis System")
    print("=" * 40)
    
    # Check if required files exist
    api_file = os.path.join(os.path.dirname(__file__), "color_analysis_api.py")
    frontend_file = os.path.join(os.path.dirname(__file__), "color_analysis_react.html")
    
    if not os.path.exists(api_file):
        print(f"❌ API file not found: {api_file}")
        return
    
    if not os.path.exists(frontend_file):
        print(f"❌ Frontend file not found: {frontend_file}")
        return
    
    print("✅ All files found!")
    print("\n📋 Starting servers...")
    print("   • API Server: http://localhost:5001")
    print("   • Frontend: http://localhost:8080/color_analysis_react.html")
    print("\n⏳ Waiting for servers to start...")
    
    # Start API server in a separate thread
    api_thread = Thread(target=run_api_server, daemon=True)
    api_thread.start()
    
    # Wait a moment for API to start
    time.sleep(3)
    
    # Start frontend server in a separate thread
    frontend_thread = Thread(target=run_frontend_server, daemon=True)
    frontend_thread.start()
    
    # Wait a moment for frontend to start
    time.sleep(2)
    
    print("\n🎉 Servers are running!")
    print("📱 Opening frontend in browser...")
    
    # Open browser
    try:
        webbrowser.open("http://localhost:8080/color_analysis_react.html")
    except:
        print("⚠️  Could not open browser automatically")
        print("   Please open: http://localhost:8080/color_analysis_react.html")
    
    print("\n🔄 Press Ctrl+C to stop all servers")
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down servers...")
        print("✅ Goodbye!")

if __name__ == "__main__":
    main() 