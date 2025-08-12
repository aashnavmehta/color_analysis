# 🎨 Color Analysis System - Startup Guide

## Quick Start

### Option 1: One-Command Startup (Recommended)
```bash
./start_color_analysis.sh
```

### Option 2: Manual Startup
```bash
# 1. Activate virtual environment
source venv/bin/activate

# 2. Start backend API (in one terminal)
cd color_analysis
python color_analysis_api.py

# 3. Start frontend server (in another terminal)
cd color_analysis
python -m http.server 8080
```

## What the Startup Script Does

✅ **Checks Prerequisites:**
- Verifies you're in the correct directory
- Checks if virtual environment exists
- Validates required packages are installed
- Ensures ports 5001 and 8080 are available

✅ **Starts Both Servers:**
- Backend API on port 5001
- Frontend server on port 8080

✅ **Provides Status Updates:**
- Shows startup progress
- Displays URLs when ready
- Handles graceful shutdown with Ctrl+C

## Access Points

Once started, you can access:
- **Frontend**: http://localhost:8080/color_analysis_react.html
- **Backend API**: http://localhost:5001
- **Health Check**: http://localhost:5001/api/health

## Troubleshooting

### If ports are in use:
```bash
# Check what's using the ports
lsof -i :5001
lsof -i :8080

# Kill processes if needed
kill -9 <PID>
```

### If dependencies are missing:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### If virtual environment doesn't exist:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Stopping the System

Press `Ctrl+C` in the terminal where you ran the startup script. The script will automatically stop both servers. 