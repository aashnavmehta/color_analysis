#!/usr/bin/env python3
"""
Debug script to see what skin colors are being extracted
"""

import sys
import os
sys.path.append('color_analysis')

from improved_dark_skin_analysis import ImprovedDarkSkinAnalyzer
import cv2
import numpy as np

def debug_skin_colors():
    """Debug the skin color extraction process"""
    
    analyzer = ImprovedDarkSkinAnalyzer()
    
    # Test images
    test_images = [
        ('spring1.png', 'Spring'),
        ('summer1.png', 'Summer'),
        ('autumn1.png', 'Autumn'),
        ('winter1.png', 'Winter')
    ]
    
    print("🔍 Skin Color Extraction Debug")
    print("=" * 50)
    
    for image_name, expected in test_images:
        image_path = f"color_analysis/examples/{image_name}"
        
        if not os.path.exists(image_path):
            print(f"❌ {image_name}: File not found")
            continue
            
        try:
            # Extract colors directly
            skin_colors, hair_colors = analyzer.extract_dominant_colors(image_path)
            
            print(f"\n📸 {image_name} (Expected: {expected})")
            print(f"Skin colors extracted: {len(skin_colors)}")
            print(f"Hair colors extracted: {len(hair_colors)}")
            
            print("\n🔍 Skin Colors (RGB -> LAB):")
            for i, color in enumerate(skin_colors):
                # Convert to LAB
                lab = cv2.cvtColor(np.array([[color]], dtype=np.uint8), cv2.COLOR_RGB2LAB)[0][0]
                l, a, b = lab
                print(f"  {i+1}. RGB{tuple(color)} -> LAB({l:.1f}, {a:.1f}, {b:.1f})")
                
                # Analyze undertone for this color
                warm_score = 0
                cool_score = 0
                
                if a > 15:
                    warm_score += 1
                elif a < -15:
                    cool_score += 1
                    
                if b > 15:
                    warm_score += 1
                elif b < -15:
                    cool_score += 1
                    
                print(f"     Warm score: {warm_score}, Cool score: {cool_score}")
            
            print("\n🔍 Hair Colors (RGB -> LAB):")
            for i, color in enumerate(hair_colors):
                lab = cv2.cvtColor(np.array([[color]], dtype=np.uint8), cv2.COLOR_RGB2LAB)[0][0]
                l, a, b = lab
                print(f"  {i+1}. RGB{tuple(color)} -> LAB({l:.1f}, {a:.1f}, {b:.1f})")
            
            print("-" * 50)
            
        except Exception as e:
            print(f"❌ {image_name}: Error - {e}")
            continue

if __name__ == "__main__":
    debug_skin_colors() 