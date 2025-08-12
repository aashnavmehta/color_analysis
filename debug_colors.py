#!/usr/bin/env python3
"""
Debug script to see actual color values and understand undertone detection
"""

import cv2
import numpy as np
from sklearn.cluster import MiniBatchKMeans
import sys
import os

# Add color_analysis to path
sys.path.append('color_analysis')
from improved_dark_skin_analysis import ImprovedDarkSkinAnalyzer

def debug_image_colors(image_path):
    """Debug the color extraction and undertone analysis for an image"""
    print(f"\n🔍 Debugging: {os.path.basename(image_path)}")
    print("=" * 60)
    
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return
    
    try:
        # Extract colors using the same method as the algorithm
        image = cv2.imread(image_path)
        if image is None:
            print(f"❌ Could not read image: {image_path}")
            return
        
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Try to detect face first
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        skin_colors = []
        hair_colors = []
        
        if len(faces) > 0:
            print(f"✅ Face detected")
            # Use detected face region
            x, y, w, h = faces[0]
            face_region = image[y:y+h, x:x+w]
            
            # Extract skin colors from face region
            face_pixels = face_region.reshape((-1, 3))
            if len(face_pixels) > 0:
                clt_skin = MiniBatchKMeans(n_clusters=min(3, len(face_pixels)), random_state=42)
                clt_skin.fit(face_pixels)
                skin_colors = clt_skin.cluster_centers_.astype(int).tolist()
            
            # Extract hair colors from region above face
            hair_y = max(0, y - h//2)
            hair_region = image[hair_y:y, x:x+w]
            hair_pixels = hair_region.reshape((-1, 3))
            if len(hair_pixels) > 0:
                clt_hair = MiniBatchKMeans(n_clusters=min(2, len(hair_pixels)), random_state=42)
                clt_hair.fit(hair_pixels)
                hair_colors = clt_hair.cluster_centers_.astype(int).tolist()
        else:
            print(f"❌ No face detected, using fallback")
            # Fallback: use entire image with clustering
            pixels = image.reshape((-1, 3))
            clt = MiniBatchKMeans(n_clusters=5, random_state=42)
            clt.fit(pixels)
            colors = clt.cluster_centers_.astype(int)
            
            # Separate by brightness (darker = hair, lighter = skin)
            avg_brightness = np.mean(colors, axis=1)
            dark_indices = np.argsort(avg_brightness)[:2]
            light_indices = np.argsort(avg_brightness)[-3:]
            
            skin_colors = colors[light_indices].tolist()
            hair_colors = colors[dark_indices].tolist()
        
        print(f"📊 Extracted {len(skin_colors)} skin colors and {len(hair_colors)} hair colors")
        
        # Analyze each skin color in LAB space
        print(f"\n🎨 Skin Color Analysis (RGB → LAB):")
        for i, skin_color in enumerate(skin_colors):
            rgb = np.array(skin_color)
            lab = cv2.cvtColor(np.array([[skin_color]], dtype=np.uint8), cv2.COLOR_RGB2LAB)[0][0]
            l, a, b = lab
            
            print(f"   Color {i+1}: RGB{rgb.tolist()} → LAB({l:.1f}, {a:.1f}, {b:.1f})")
            
            # Analyze undertone for this color
            warm_score = 0
            cool_score = 0
            
            if a > 3:  # More red (warm)
                warm_score += 1
            elif a < -3:  # More green (cool)
                cool_score += 1
            
            if b > 3:  # More yellow (warm)
                warm_score += 1
            elif b < -3:  # More blue (cool)
                cool_score += 1
            
            if l > 50:  # Lighter skin
                if a > 0:
                    warm_score += 0.5
                elif a < 0:
                    cool_score += 0.5
            
            undertone = "warm" if warm_score > cool_score else "cool" if cool_score > warm_score else "neutral"
            print(f"     → Warm: {warm_score}, Cool: {cool_score}, Undertone: {undertone}")
        
        # Test the full algorithm
        analyzer = ImprovedDarkSkinAnalyzer()
        metrics = analyzer.calculate_dark_skin_metrics(skin_colors, hair_colors)
        undertone, confidence = analyzer.analyze_dark_skin_undertone(skin_colors)
        
        print(f"\n🔬 Full Algorithm Results:")
        print(f"   SIVC Metrics: {metrics}")
        print(f"   Undertone: {undertone} (confidence: {confidence:.2f})")
        
        # Classify season
        season, conf, reasoning = analyzer.classify_dark_skin_season(metrics, skin_colors, hair_colors)
        print(f"   Season: {season} (confidence: {conf:.2f})")
        print(f"   Reasoning: {reasoning}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Debug multiple images"""
    test_images = [
        "color_analysis/examples/spring1.png",
        "color_analysis/examples/summer1.png", 
        "color_analysis/examples/autumn1.png",
        "color_analysis/examples/winter1.png",
    ]
    
    print("🔍 Color Analysis Debug")
    print("=" * 60)
    
    for image_path in test_images:
        debug_image_colors(image_path)

if __name__ == "__main__":
    main() 