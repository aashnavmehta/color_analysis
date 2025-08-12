# Color Analysis System - Core Files

This directory contains the essential files for running the color analysis system with the improved dark skin algorithm.

## 📁 Files

### Core System Files
- **`color_analysis_api.py`** - Main Flask API server that handles image analysis requests
- **`improved_dark_skin_analysis.py`** - The improved dark skin algorithm (primary analysis method)
- **`color_analysis_react.html`** - React frontend for the web interface

### Supporting Files
- **`test_sample.jpg`** - Sample image for testing the system
- **`start_color_analysis.py`** - Original startup script (optional, main startup is in project root)

## 🚀 Quick Start

The main startup script is in the project root:
```bash
python start_color_analysis_system.py
```

This will start both the API server and frontend automatically.

## 🔧 Manual Start

If you want to start components individually:

1. **Start API Server:**
   ```bash
   python color_analysis_api.py
   ```

2. **Start Frontend Server:**
   ```bash
   python -m http.server 8080
   ```

3. **Access Frontend:**
   Open `http://localhost:8080/color_analysis_react.html`

## 🎯 System Architecture

- **API Server**: Runs on `http://localhost:5001`
- **Frontend**: Served on `http://localhost:8080`
- **Primary Algorithm**: Improved Dark Skin Algorithm
- **Fallback**: SkinToneClassifier and traditional analysis

## 📊 Health Check

Test the system status:
```bash
curl http://localhost:5001/api/health
```

## 🧪 Testing

Run the test script from the project root:
```bash
python test_improved_algorithm.py
```

---

**Note**: This directory contains only the essential files needed to run the color analysis system. All development, training, and alternative algorithm files have been removed for clarity. 