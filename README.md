# 🎨 Seasonal Color Analysis System

A sophisticated color analysis system that determines your seasonal color palette using advanced computer vision and the Deep Seasonal Color Analysis System (DSCAS) methodology. This system is specifically optimized for diverse skin tones and provides accurate seasonal classifications with confidence scores and percentage breakdowns.

## 🌟 Features

- **Advanced Color Analysis**: Uses SIVC (Subtone, Intensity, Value, Contrast) metrics for precise season classification
- **Diverse Skin Tone Support**: Optimized for dark skin tones and South Asian populations
- **Hybrid Classification**: Combines multiple algorithms for improved accuracy
- **Season Percentages**: Shows how much of each season you are (e.g., 80% Summer, 15% Winter, 5% Spring)
- **Interactive Web Interface**: React frontend with real-time analysis
- **Shopping Integration**: Color-matched product recommendations
- **Try-On Features**: Virtual try-on capabilities for recommended products
- **Offline Capability**: Core analysis works without internet connection

## 🔬 How It Works: SIVC Algorithm Deep Dive

### What is SIVC?

**SIVC** stands for **Subtone, Intensity, Value, Contrast** - the four fundamental metrics used in the Deep Seasonal Color Analysis System (DSCAS) to determine your color season.

### The Four SIVC Metrics

#### 1. Subtone (S) - Warm vs Cool Undertone
- **Method**: Uses CIELab color space analysis (most accurate for undertones)
- **a* channel**: Red-green axis (positive = red/warm, negative = green/cool)
- **b* channel**: Blue-yellow axis
- **Analysis**: Examines multiple skin colors and averages the results

```python
# Example thresholds
if a > 145:  # More red (warm)
    warm_score += 1.5
elif a < 135:  # More green (cool)
    cool_score += 1.5
```

#### 2. Intensity (I) - Saturation Level
- **Method**: Skin color saturation from HSV color space
- **High Intensity (>0.35)**: Clear, vibrant, saturated colors
- **Low Intensity (<0.35)**: Muted, soft, desaturated colors

```python
intensity = skin_hsv[1] / 255.0  # Normalize to [0,1]
```

#### 3. Value (V) - Brightness Level
- **Method**: Overall brightness of skin from HSV color space
- **High Value (>0.45)**: Light, bright skin tones
- **Low Value (<0.45)**: Deep, dark skin tones

```python
value = skin_hsv[2] / 255.0  # Normalize to [0,1]
```

#### 4. Contrast (C) - Hair vs Skin Difference
- **Method**: Brightness difference between hair and skin
- **High Contrast (>0.12)**: Big difference between hair and skin brightness
- **Low Contrast (<0.12)**: Similar brightness between hair and skin

```python
contrast = abs(skin_hsv[2] - hair_hsv[2]) / 255.0
```

### Season Classification Logic

Each season has a unique SIVC signature:

#### 🌱 Spring: [1,1,1,1] - Warm, High Intensity, High Value, High Contrast
```python
spring_score = 0
if intensity > 0.35: spring_score += 2  # High intensity
if value > 0.45: spring_score += 2      # High value  
if contrast > 0.12: spring_score += 2   # High contrast
if undertone == "warm": spring_score += 1  # Warm undertone
```
**Characteristics:** Clear, bright, warm colors like peach, coral, golden yellow

#### 🌺 Summer: [0,0,1,0] - Cool, Low Intensity, High Value, Low Contrast
```python
summer_score = 0
if intensity < 0.35: summer_score += 2  # Low intensity
if value > 0.35: summer_score += 2      # Moderate value
if contrast < 0.12: summer_score += 2   # Low contrast
if undertone == "cool": summer_score += 2  # Cool undertone
```
**Characteristics:** Soft, muted, cool colors like lavender, powder blue, rose pink

#### 🍂 Autumn: [1,0,0,0] - Warm, Low Intensity, Low Value, Low Contrast
```python
autumn_score = 0
if intensity < 0.35: autumn_score += 2  # Low intensity
if value < 0.45: autumn_score += 2      # Low value
if contrast < 0.12: autumn_score += 2   # Low contrast
if undertone == "warm": autumn_score += 2  # Warm undertone
```
**Characteristics:** Rich, earthy, warm colors like burnt orange, olive, mustard

#### ❄️ Winter: [0,1,0,1] - Cool, High Intensity, Low Value, High Contrast
```python
winter_score = 0
if intensity > 0.35: winter_score += 1  # High intensity
if value < 0.45: winter_score += 1      # Low value
if contrast > 0.12: winter_score += 1   # High contrast
```
**Characteristics:** Deep, vivid, cool colors like royal blue, emerald, fuchsia

### The Algorithm Process

#### Step 1: Image Processing
```python
# Face Detection
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
faces = face_cascade.detectMultiScale(gray, 1.1, 4)

# Skin Color Extraction with Filtering
filtered_pixels = []
for pixel in face_pixels:
    r, g, b = pixel
    if r > 60 and g > 40 and b > 30:  # Realistic skin range
        if abs(r - g) < 30 and abs(g - b) < 30:  # Not too saturated
            filtered_pixels.append(pixel)
```

#### Step 2: Color Clustering
```python
# Extract dominant colors using K-means clustering
clt_skin = MiniBatchKMeans(n_clusters=3, random_state=42)
clt_skin.fit(filtered_pixels)
skin_colors = clt_skin.cluster_centers_.astype(int).tolist()
```

#### Step 3: SIVC Calculation
```python
# Convert to HSV for analysis
skin_hsv = cv2.cvtColor(skin_color_array, cv2.COLOR_RGB2HSV)[0][0]
hair_hsv = cv2.cvtColor(hair_color_array, cv2.COLOR_RGB2HSV)[0][0]

# Calculate metrics
intensity = skin_hsv[1] / 255.0  # Saturation
value = skin_hsv[2] / 255.0      # Brightness  
contrast = abs(skin_hsv[2] - hair_hsv[2]) / 255.0  # Difference
```

#### Step 4: Season Scoring
```python
# Each season gets points based on how well it matches the SIVC profile
season_scores = {
    'Spring': spring_score,
    'Summer': summer_score, 
    'Autumn': autumn_score,
    'Winter': winter_score
}

best_season = max(season_scores, key=season_scores.get)
```

#### Step 5: Confidence & Percentages
```python
# Confidence based on score strength
confidence = min(1.0, max(0.6, best_score / max_possible_score))

# Season percentages for each season
season_percentages = {
    'Spring': round((adjusted_scores['Spring'] / adjusted_total) * 100, 1),
    'Summer': round((adjusted_scores['Summer'] / adjusted_total) * 100, 1),
    # ... etc
}
```

### Color Space Magic

The system uses multiple color spaces for optimal analysis:

- **RGB**: Red, Green, Blue (what cameras capture)
- **HSV**: Hue, Saturation, Value (better for color analysis)
- **LAB**: Lightness, a*, b* (best for undertone analysis)

```python
# Convert for different analyses
skin_hsv = cv2.cvtColor(skin_color_array, cv2.COLOR_RGB2HSV)
skin_lab = cv2.cvtColor(skin_color_array, cv2.COLOR_RGB2LAB)
```

## 🎨 SIVC Metrics Deep Dive

### **S - Subtone (Warm vs Cool Undertone)**

**What it is:** The underlying color temperature of your skin - whether you have golden/warm or pink/cool undertones.

**How it's measured:**
- Uses **CIELab color space** (most accurate for undertones)
- **a* channel**: Red-green axis (positive = red/warm, negative = green/cool)
- **b* channel**: Blue-yellow axis (positive = yellow/warm, negative = blue/cool)

**Examples:**
- **Warm Subtone**: Golden, peachy, yellow undertones
- **Cool Subtone**: Pink, blue, olive undertones
- **Neutral Subtone**: Balanced between warm and cool

**Seasonal Impact:**
- **Spring & Autumn**: Warm undertones
- **Summer & Winter**: Cool undertones

---

### **I - Intensity (Saturation Level)**

**What it is:** How saturated or muted your skin color is - whether you have clear, vibrant coloring or soft, muted coloring.

**How it's measured:**
- Uses **HSV color space** (Hue, Saturation, Value)
- **Saturation channel**: How pure vs gray the color is
- Range: 0% (completely gray) to 100% (fully saturated)

**Examples:**
- **High Intensity (>35%)**: Clear, vibrant, saturated skin
- **Low Intensity (<35%)**: Soft, muted, desaturated skin

**Seasonal Impact:**
- **Spring & Winter**: High intensity (clear, vibrant)
- **Summer & Autumn**: Low intensity (soft, muted)

---

### **V - Value (Brightness Level)**

**What it is:** How light or dark your overall coloring is - the brightness level of your skin.

**How it's measured:**
- Uses **HSV color space**
- **Value channel**: How light vs dark the color is
- Range: 0% (black) to 100% (white)

**Examples:**
- **High Value (>45%)**: Light, bright skin tones
- **Low Value (<45%)**: Deep, dark skin tones

**Seasonal Impact:**
- **Spring & Summer**: High value (light, bright)
- **Autumn & Winter**: Low value (deep, dark)

---

### **C - Contrast (Hair vs Skin Difference)**

**What it is:** The brightness difference between your hair and skin - how dramatic or soft your overall appearance is.

**How it's measured:**
- **Difference** between hair brightness and skin brightness
- Uses **HSV Value channel** for both hair and skin
- Range: 0% (same brightness) to 100% (maximum difference)

**Examples:**
- **High Contrast (>12%)**: Big difference between hair and skin brightness
- **Low Contrast (<12%)**: Similar brightness between hair and skin

**Seasonal Impact:**
- **Spring & Winter**: High contrast (dramatic appearance)
- **Summer & Autumn**: Low contrast (soft appearance)

---

## 🎯 How SIVC Metrics Work Together

### **Season Signatures:**

#### **🌱 Spring: [1,1,1,1]**
- **Subtone**: Warm ✅
- **Intensity**: High ✅ (clear, vibrant)
- **Value**: High ✅ (light, bright)
- **Contrast**: High ✅ (dramatic)

#### **🌺 Summer: [0,0,1,0]**
- **Subtone**: Cool ✅
- **Intensity**: Low ✅ (soft, muted)
- **Value**: High ✅ (light, bright)
- **Contrast**: Low ✅ (soft)

#### **🍂 Autumn: [1,0,0,0]**
- **Subtone**: Warm ✅
- **Intensity**: Low ✅ (soft, muted)
- **Value**: Low ✅ (deep, dark)
- **Contrast**: Low ✅ (soft)

#### **❄️ Winter: [0,1,0,1]**
- **Subtone**: Cool ✅
- **Intensity**: High ✅ (clear, vibrant)
- **Value**: Low ✅ (deep, dark)
- **Contrast**: High ✅ (dramatic)

---

## 🔬 Real-World SIVC Examples

### **Example 1: Clear Winter**
```
Subtone: Cool (pink undertones)
Intensity: 65% (very saturated, clear)
Value: 35% (medium-dark skin)
Contrast: 25% (dark hair, medium skin = high contrast)
Result: Winter (cool + high intensity + low value + high contrast)
```

### **Example 2: Soft Autumn**
```
Subtone: Warm (golden undertones)
Intensity: 25% (muted, soft)
Value: 40% (medium-dark skin)
Contrast: 8% (similar hair/skin brightness)
Result: Autumn (warm + low intensity + low value + low contrast)
```

### **Example 3: Light Spring**
```
Subtone: Warm (peachy undertones)
Intensity: 55% (clear, vibrant)
Value: 70% (light skin)
Contrast: 20% (light skin, darker hair)
Result: Spring (warm + high intensity + high value + high contrast)
```

---

## 💡 Why SIVC Metrics Matter

### **For Color Analysis:**
1. **Subtone**: Determines warm vs cool color families
2. **Intensity**: Determines clear vs muted color choices
3. **Value**: Determines light vs dark color ranges
4. **Contrast**: Determines dramatic vs soft styling

### **For Styling:**
- **High Contrast**: Can handle bold color combinations
- **Low Contrast**: Look better in monochromatic or similar tones
- **High Intensity**: Can wear bright, saturated colors
- **Low Intensity**: Look better in soft, muted colors

### **For Makeup:**
- **Warm Subtone**: Gold, peach, coral makeup
- **Cool Subtone**: Silver, pink, blue makeup
- **High Value**: Light, bright makeup
- **Low Value**: Deep, rich makeup

These four metrics work together to create your unique **seasonal color signature**! 🎨✨

## 🎯 Understanding Close Scores: Winter vs Autumn

### Why Winter and Autumn Often Have Similar Scores

**Winter and Autumn frequently have close scores** because they share several key characteristics, which reflects the real complexity of seasonal color analysis.

#### Shared Characteristics:
1. **Low Value (Brightness)**: Both Winter and Autumn have darker skin tones
2. **Low Intensity**: Both can have muted, less saturated colors  
3. **Low Contrast**: Both can have similar hair/skin brightness differences

#### Key Differences:
- **Winter**: Cool undertone + High intensity + High contrast
- **Autumn**: Warm undertone + Low intensity + Low contrast

### The Scoring Overlap

```python
# Winter scoring
if intensity > 0.35: winter_score += 2  # High intensity
if value < 0.45: winter_score += 2      # Low value (same as Autumn)
if contrast > 0.12: winter_score += 2   # High contrast
if undertone == "cool": winter_score += 2  # Cool undertone

# Autumn scoring  
if intensity < 0.35: autumn_score += 2  # Low intensity (opposite of Winter)
if value < 0.45: autumn_score += 2      # Low value (same as Winter)
if contrast < 0.12: autumn_score += 2   # Low contrast (opposite of Winter)
if undertone == "warm": autumn_score += 2  # Warm undertone (opposite of Winter)
```

#### The Overlap Problem:
- **Value < 0.45**: Both Winter and Autumn get +2 points
- **If intensity is around 0.35**: One gets +2, the other gets +0
- **If contrast is around 0.12**: One gets +2, the other gets +0
- **Undertone**: Usually the main differentiator

### Real-World Examples

#### Common Subtypes with Similar Characteristics:
- **Deep Winter** vs **Deep Autumn**: Very similar characteristics
- **Soft Winter** vs **Soft Autumn**: Both muted, low contrast
- **Dark skin tones**: Often have similar value/intensity patterns

#### This is Normal and Expected:
The **close scores between Winter and Autumn** actually reflect the **real complexity** of seasonal color analysis. Many people have characteristics of both seasons, which is why:

- **Primary season**: The dominant one (determined by hybrid algorithm)
- **Season percentages**: Show the mix (e.g., 60% Winter, 35% Autumn, 5% others)
- **This helps with styling**: You can borrow colors from your secondary season

### How the Algorithm Handles Close Scores

1. **Hybrid Classification**: Uses improved algorithm + SkinToneClassifier for final verdict
2. **Percentage Calculation**: Shows the mix of characteristics
3. **Technical Analysis**: Displays raw scores for transparency
4. **Confidence Scoring**: Higher confidence when scores are more distinct

#### Example Results:
```
Primary Season: Winter (85% confidence)
Season Breakdown:
- Winter: 65.2%
- Autumn: 28.7% 
- Summer: 4.1%
- Spring: 2.0%

Technical Analysis:
- Winter Score: 8 points
- Autumn Score: 7 points
- Summer Score: 2 points
- Spring Score: 1 point
```

This shows that while **Winter is the primary season**, the person has **strong Autumn characteristics** and can successfully wear colors from both seasons.

### Styling Implications

When you have close scores between seasons:

1. **Primary Season**: Your dominant palette
2. **Secondary Season**: Colors you can borrow successfully
3. **Avoid**: Colors from seasons with very low percentages
4. **Experiment**: Try colors from your secondary season

**Example**: A Winter with 65% Winter, 28% Autumn can wear:
- ✅ **Winter colors**: Deep blues, emeralds, pure whites
- ✅ **Autumn colors**: Rich browns, deep oranges, olive greens
- ❌ **Avoid**: Light Spring colors or soft Summer pastels

This **seasonal overlap** is a feature of the algorithm, not a bug - it reflects the nuanced reality of human coloring! 🎨

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Virtual environment (recommended)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd online_shopper
```

2. **Create and activate virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

### Running the Color Analysis System

#### Option 1: Use the Startup Script (Recommended)
```bash
chmod +x start_color_analysis.sh
./start_color_analysis.sh
```

#### Option 2: Manual Start
```bash
# Terminal 1: Start Flask API backend
cd color_analysis
source ../venv/bin/activate
python color_analysis_api.py

# Terminal 2: Start React frontend
cd color_analysis
source ../venv/bin/activate
python -m http.server 8080
```

#### Option 3: Color Shopping Demo
```bash
chmod +x start_color_shopping_demo.sh
./start_color_shopping_demo.sh
```

### Access Points
- **Color Analysis**: http://localhost:8080
- **API Endpoint**: http://localhost:5001
- **Shopping Demo**: http://localhost:8501

## 📁 Project Structure

```
online_shopper/
├── color_analysis/                 # Main color analysis system
│   ├── improved_dark_skin_analysis.py  # Core SIVC algorithm
│   ├── color_analysis_api.py      # Flask API backend
│   ├── color_analysis_react.html  # React frontend
│   └── examples/                  # Test images
├── color_shopping_demo/           # Shopping integration
│   ├── real_shopping_integration.py  # Streamlit shopping app
│   └── green_dress.jpeg          # Try-on image
├── deep-seasonal-color-analysis-system/  # DSCAS methodology
├── SkinToneClassifier/            # Additional skin tone analysis
├── agents/                        # AI agents for enhanced analysis
├── start_color_analysis.sh        # Startup script
├── start_color_shopping_demo.sh   # Shopping demo startup
└── requirements.txt               # Python dependencies
```

## 🎯 How to Use

### 1. Upload Your Photo
- Use a clear, well-lit photo with your face visible
- Natural lighting works best
- Avoid heavy makeup or filters

### 2. Get Your Analysis
- **Primary Season**: Your dominant color season
- **Confidence Score**: How well you fit your season (0.6-1.0)
- **Season Percentages**: Breakdown of all seasons (e.g., 80% Summer, 15% Winter, 5% Spring)
- **Detailed Metrics**: SIVC values and reasoning

### 3. Explore Recommendations
- **Color-Matched Products**: Items that complement your season
- **Try-On Features**: Virtual try-on for selected items
- **Shopping Links**: Direct links to purchase recommended items

## 🔧 Advanced Features

### South Asian Optimizations
The algorithm includes special considerations for South Asian skin tones:

```python
# Light-medium cool tones (common in South Asian Summer)
if 0.4 < value < 0.7 and undertone == "cool": 
    summer_score += 2

# Warm Autumn characteristics
if value < 0.35 and undertone == "warm": 
    autumn_score += 1
```

### Hybrid Classification
Combines multiple algorithms for improved accuracy:

```python
# Combines improved algorithm with SkinToneClassifier
if algorithm_agreement:
    final_season = agreed_season
elif improved_confidence > skintone_confidence:
    final_season = improved_season
else:
    final_season = skintone_season
```

### Offline Capability
- **Core Analysis**: Works completely offline
- **Product Images**: Can be stored locally for full offline functionality
- **No Internet Required**: For basic color analysis and season classification

## 🧪 Testing and Validation

### Test Images
The system includes example images in `color_analysis/examples/` for validation:
- Spring test images
- Summer test images  
- Autumn test images
- Winter test images

### Accuracy Targets
- **Minimum 66% accuracy** across all seasons
- **Balanced detection** for diverse populations
- **Robust performance** across different lighting conditions

## 🔍 Troubleshooting

### Common Issues

1. **"command not found: python"**
   - Ensure virtual environment is activated: `source venv/bin/activate`
   - Check Python installation: `python3 --version`

2. **Port already in use**
   - Kill existing processes: `pkill -f streamlit` or `pkill -f python`
   - Use different ports in configuration

3. **Import errors**
   - Verify all dependencies are installed: `pip install -r requirements.txt`
   - Check Python path and virtual environment activation

4. **Image analysis fails**
   - Ensure image has clear face visibility
   - Check image format (JPG, PNG supported)
   - Verify image file is not corrupted

### Debug Mode
Enable debug output by setting environment variable:
```bash
export DEBUG_COLOR_ANALYSIS=1
```

## 📊 Performance Metrics

### Current Performance
- **Spring Detection**: Optimized for balanced detection
- **Summer Detection**: Enhanced for light-medium skin tones
- **Autumn Detection**: Strong performance for warm undertones
- **Winter Detection**: Improved contrast-based detection

### Algorithm Improvements
- **SIVC Thresholds**: Continuously refined based on testing
- **Skin Tone Filtering**: Enhanced for diverse populations
- **Confidence Calculation**: Capped at 100% with minimum 60% baseline
- **Season Percentages**: Ensures non-negative values and proper distribution

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with multiple skin tones and lighting conditions
5. Submit a pull request

### Testing Guidelines
- Test with diverse skin tones
- Validate across different lighting conditions
- Ensure balanced season detection
- Maintain minimum 66% accuracy target

## 📚 Technical References

### Research Papers
- **ECCV Paper**: Seasonal Color Analysis methodology
- **DSCAS**: Deep Seasonal Color Analysis System
- **CIELab Color Space**: Perceptually uniform color analysis

### Libraries Used
- **OpenCV**: Computer vision and image processing
- **scikit-learn**: Machine learning and clustering
- **PIL/Pillow**: Image manipulation
- **Flask**: Web API backend
- **Streamlit**: Interactive web applications
- **React**: Frontend user interface

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Deep Seasonal Color Analysis System (DSCAS)** for the SIVC methodology
- **OpenCV** community for computer vision tools
- **South Asian Color Analysis** research for population-specific optimizations
- **Color Theory** experts for seasonal classification insights

---

**🎨 Discover Your Perfect Colors with Science!** ✨ 