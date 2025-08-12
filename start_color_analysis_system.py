#!/usr/bin/env python3
"""
Comprehensive startup script for the Color Analysis System
Runs both the Flask API backend and serves the React frontend
"""

import subprocess
import sys
import os
import time
import webbrowser
import requests
from threading import Thread
import signal
import atexit

# Global variables to track processes
api_process = None
frontend_process = None

def cleanup_processes():
    """Clean up processes on exit"""
    global api_process, frontend_process
    
    if api_process:
        print("🛑 Stopping API server...")
        api_process.terminate()
        try:
            api_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            api_process.kill()
    
    if frontend_process:
        print("🛑 Stopping frontend server...")
        frontend_process.terminate()
        try:
            frontend_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            frontend_process.kill()

def signal_handler(signum, frame):
    """Handle interrupt signals"""
    print("\n🛑 Received interrupt signal, shutting down...")
    cleanup_processes()
    sys.exit(0)

def check_dependencies():
    """Check if all required dependencies are available"""
    print("🔍 Checking dependencies...")
    
    # Check if we're in the right directory
    if not os.path.exists("color_analysis"):
        print("❌ color_analysis directory not found. Please run this script from the project root.")
        return False
    
    # Check if required files exist
    required_files = [
        "color_analysis/color_analysis_api.py",
        "color_analysis/color_analysis_react.html",
        "color_analysis/improved_dark_skin_analysis.py"
    ]
    
    for file_path in required_files:
        if not os.path.exists(file_path):
            print(f"❌ Required file not found: {file_path}")
            return False
    
    print("✅ All required files found!")
    return True

def check_virtual_environment():
    """Check if we're in a virtual environment"""
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual environment detected")
        return True
    else:
        print("⚠️  No virtual environment detected. Consider activating one for better dependency management.")
        return False

def run_api_server():
    """Run the Flask API server"""
    global api_process
    print("🚀 Starting Flask API server...")
    
    try:
        # Change to color_analysis directory and run the API
        api_process = subprocess.Popen([
            sys.executable, "color_analysis_api.py"
        ], cwd="color_analysis")
        
        print(f"✅ API server started with PID: {api_process.pid}")
        return api_process
        
    except Exception as e:
        print(f"❌ Failed to start API server: {e}")
        return None

def run_frontend_server():
    """Run the frontend server"""
    global frontend_process
    print("🌐 Starting frontend server...")
    
    try:
        # Change to color_analysis directory and run the HTTP server
        frontend_process = subprocess.Popen([
            sys.executable, "-m", "http.server", "8080"
        ], cwd="color_analysis")
        
        print(f"✅ Frontend server started with PID: {frontend_process.pid}")
        return frontend_process
        
    except Exception as e:
        print(f"❌ Failed to start frontend server: {e}")
        return None

def wait_for_api_server():
    """Wait for the API server to be ready"""
    print("⏳ Waiting for API server to be ready...")
    
    max_attempts = 30
    attempt = 0
    
    while attempt < max_attempts:
        try:
            response = requests.get("http://localhost:5001/api/health", timeout=2)
            if response.status_code == 200:
                data = response.json()
                print("✅ API server is ready!")
                print(f"   📊 SkinToneClassifier: {'✅' if data.get('skintone_available') else '❌'}")
                print(f"   🎯 Improved Dark Skin: {'✅' if data.get('improved_dark_skin_available') else '❌'}")
                return True
        except requests.exceptions.RequestException:
            pass
        
        attempt += 1
        time.sleep(1)
        if attempt % 5 == 0:
            print(f"   ⏳ Still waiting... ({attempt}/{max_attempts})")
    
    print("❌ API server failed to start within timeout")
    return False

def main():
    """Main startup function"""
    print("🎨 Color Analysis System")
    print("=" * 50)
    
    # Set up signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    atexit.register(cleanup_processes)
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Check virtual environment
    check_virtual_environment()
    
    print("\n📋 Starting servers...")
    print("   • API Server: http://localhost:5001")
    print("   • Frontend: http://localhost:8080/color_analysis_react.html")
    
    # Start API server
    api_process = run_api_server()
    if not api_process:
        print("❌ Failed to start API server")
        return
    
    # Wait for API server to be ready
    if not wait_for_api_server():
        print("❌ API server failed to start properly")
        cleanup_processes()
        return
    
    # Start frontend server
    frontend_process = run_frontend_server()
    if not frontend_process:
        print("❌ Failed to start frontend server")
        cleanup_processes()
        return
    
    # Wait a moment for frontend to start
    time.sleep(2)
    
    print("\n🎉 All servers are running!")
    print("📱 Opening frontend in browser...")
    
    # Open browser
    try:
        webbrowser.open("http://localhost:8080/color_analysis_react.html")
        print("✅ Browser opened successfully")
    except Exception as e:
        print(f"⚠️  Could not open browser automatically: {e}")
        print("   Please manually open: http://localhost:8080/color_analysis_react.html")
    
    print("\n🔄 Press Ctrl+C to stop all servers")
    print("📊 API Health Check: http://localhost:5001/api/health")
    
    try:
        # Keep main thread alive and monitor processes
        while True:
            # Check if processes are still running
            if api_process and api_process.poll() is not None:
                print("❌ API server stopped unexpectedly")
                break
            
            if frontend_process and frontend_process.poll() is not None:
                print("❌ Frontend server stopped unexpectedly")
                break
            
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutting down servers...")
    finally:
        cleanup_processes()
        print("✅ Goodbye!")

if __name__ == "__main__":
    main() 