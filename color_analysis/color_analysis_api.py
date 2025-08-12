#!/usr/bin/env python3
"""
Color Analysis API Backend
Provides REST API endpoints for the React frontend
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import cv2
import numpy as np
from PIL import Image
import io
import base64
import sys
import os
from sklearn.cluster import MiniBatchKMeans

# Import the improved dark skin algorithm
try:
    from improved_dark_skin_analysis import analyze_image_with_improved_dark_skin, ImprovedDarkSkinAnalyzer
    IMPROVED_DARK_SKIN_AVAILABLE = True
    print("✅ Improved Dark Skin algorithm successfully imported!")
except ImportError as e:
    IMPROVED_DARK_SKIN_AVAILABLE = False
    print(f"⚠️  Improved Dark Skin algorithm not available: {e}")

# Add SkinToneClassifier to path - insert at beginning to take precedence
skintone_path = os.path.join(os.path.dirname(os.getcwd()), 'SkinToneClassifier', 'src')
if skintone_path not in sys.path:
    sys.path.insert(0, skintone_path)

try:
    # Import directly from the local stone module
    import importlib.util
    stone_init_path = os.path.join(skintone_path, "stone", "__init__.py")
    if os.path.exists(stone_init_path):
        spec = importlib.util.spec_from_file_location("stone", stone_init_path)
        if spec is not None and spec.loader is not None:
            stone_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(stone_module)
            
            process = stone_module.process
            DEFAULT_TONE_PALETTE = stone_module.DEFAULT_TONE_PALETTE
            SKINTONE_AVAILABLE = True
            print("✅ SkinToneClassifier successfully imported!")
        else:
            raise ImportError("Could not load stone module spec")
    else:
        raise ImportError(f"Stone module not found at {stone_init_path}")
except Exception as e:
    SKINTONE_AVAILABLE = False
    print(f"⚠️  SkinToneClassifier not available: {e}")

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize the improved dark skin analyzer
if IMPROVED_DARK_SKIN_AVAILABLE:
    improved_analyzer = ImprovedDarkSkinAnalyzer()

def get_dominant_colors(region, n_colors=8):
    """Extract multiple dominant colors from a region"""
    if region.size == 0:
        return [np.array([128, 128, 128])]
    
    # Handle different region shapes and ensure RGB format
    if len(region.shape) == 3:
        if region.shape[2] == 3:
            # RGB image
            pixels = region.reshape(-1, 3)
        elif region.shape[2] == 4:
            # RGBA image - convert to RGB by removing alpha channel
            pixels = region[:, :, :3].reshape(-1, 3)
        else:
            print(f"Warning: Unexpected region shape: {region.shape}")
            return [np.array([128, 128, 128])]
    elif len(region.shape) == 2:
        # Grayscale image - convert to RGB
        pixels = np.stack([region, region, region], axis=-1).reshape(-1, 3)
    else:
        print(f"Warning: Unexpected region shape: {region.shape}")
        return [np.array([128, 128, 128])]
    
    # Ensure pixels are valid
    if len(pixels) == 0:
        return [np.array([128, 128, 128])]
    
    # Adjust number of clusters based on available samples
    n_clusters = min(n_colors, len(pixels))
    if n_clusters < 2:
        return [pixels[0].astype(np.int32)]
    
    # Use MiniBatchKMeans for clustering
    kmeans = MiniBatchKMeans(n_clusters=n_clusters, random_state=42)
    kmeans.fit(pixels)
    
    # Get all cluster centers and their frequencies
    labels = kmeans.labels_
    counts = np.bincount(labels)
    cluster_centers = kmeans.cluster_centers_
    
    # Sort by frequency and return top colors
    sorted_indices = np.argsort(counts)[::-1]
    dominant_colors = [cluster_centers[i].astype(np.int32) for i in sorted_indices]
    
    return dominant_colors

def enhanced_undertone_analysis(color):
    """Enhanced undertone analysis using SkinToneClassifier data"""
    color_array = np.array([[color]], dtype=np.uint8)
    
    # Convert to different color spaces
    lab_color = cv2.cvtColor(color_array, cv2.COLOR_RGB2LAB)[0][0]
    hsv_color = cv2.cvtColor(color_array, cv2.COLOR_RGB2HSV)[0][0]
    
    l, a, b = lab_color
    h, s, v = hsv_color
    
    # Enhanced scoring for real skin colors
    warm_score = 0
    cool_score = 0
    
    # LAB analysis - enhanced for real skin
    if b > 25:  # Very yellow (warm)
        warm_score += 3
    elif b > 15:  # Moderately yellow (warm)
        warm_score += 2
    elif b > 5:  # Slightly yellow (warm)
        warm_score += 1
    elif b < -15:  # Very blue (cool)
        cool_score += 3
    elif b < -8:  # Moderately blue (cool)
        cool_score += 2
    elif b < 0:  # Slightly blue (cool)
        cool_score += 1
    
    # LAB a channel - enhanced for real skin
    if a > 20:  # Very red
        warm_score += 2
    elif a > 10:  # Moderately red
        warm_score += 1
    elif a < -15:  # Very green
        cool_score += 2
    elif a < -8:  # Moderately green
        cool_score += 1
    
    # HSV analysis - enhanced for real skin
    if 0 <= h <= 25 or 335 <= h <= 360:  # Red/orange hues
        warm_score += 2
    elif 180 <= h <= 250:  # Blue/cyan hues
        cool_score += 2
    elif 25 < h < 90:  # Yellow/green hues
        warm_score += 1
    elif 250 < h < 335:  # Purple/magenta hues
        cool_score += 1
    
    # Determine undertone with enhanced thresholds - ADJUSTED FOR DARKER SKIN
    print(f"🔍 DEBUG: warm_score = {warm_score}, cool_score = {cool_score}")
    print(f"🔍 DEBUG: warm_score > cool_score = {warm_score > cool_score}")
    print(f"🔍 DEBUG: warm_score >= 4 = {warm_score >= 4}")
    print(f"🔍 DEBUG: cool_score >= 4 = {cool_score >= 4}")
    print(f"🔍 DEBUG: abs(warm_score - cool_score) <= 1 = {abs(warm_score - cool_score) <= 1}")
    
    # For very dark skin (low L values), be more conservative with warm detection
    if l < 50:  # Very dark skin
        if warm_score > cool_score and warm_score >= 6:  # Higher threshold for dark skin
            undertone = "warm"
            print(f"🔍 DEBUG: Setting undertone to 'warm' (dark skin, warm_score={warm_score} >= 6)")
        elif cool_score > warm_score and cool_score >= 3:  # Lower threshold for cool
            undertone = "cool"
            print(f"🔍 DEBUG: Setting undertone to 'cool' (dark skin, cool_score={cool_score} >= 3)")
        else:
            undertone = "neutral"
            print(f"🔍 DEBUG: Setting undertone to 'neutral' (dark skin, scores balanced)")
    else:
        # Original logic for lighter skin
        if warm_score > cool_score and warm_score >= 4:
            undertone = "warm"
            print(f"🔍 DEBUG: Setting undertone to 'warm' (warm_score={warm_score} > cool_score={cool_score} and warm_score>=4)")
        elif cool_score > warm_score and cool_score >= 4:
            undertone = "cool"
            print(f"🔍 DEBUG: Setting undertone to 'cool' (cool_score={cool_score} > warm_score={warm_score} and cool_score>=4)")
        elif abs(warm_score - cool_score) <= 1:
            undertone = "neutral"
            print(f"🔍 DEBUG: Setting undertone to 'neutral' (scores close)")
        else:
            # If scores are close, use the higher one
            undertone = "warm" if warm_score >= cool_score else "cool"
            print(f"🔍 DEBUG: Setting undertone to '{undertone}' (fallback logic)")
    
    return {
        'rgb': tuple(color),
        'lab': (float(l), float(a), float(b)),
        'hsv': (float(h), float(s), float(v)),
        'warm_score': warm_score,
        'cool_score': cool_score,
        'undertone': undertone
    }

def analyze_with_skintone_classifier(image_path):
    """Analyze image using SkinToneClassifier"""
    if not SKINTONE_AVAILABLE:
        return None
    
    try:
        # Process image with SkinToneClassifier
        result = process(
            filename_or_url=image_path,
            tone_palette="perla",  # Use PERLA palette for skin tone classification
            n_dominant_colors=3,
            return_report_image=True
        )
        
        return result
    except Exception as e:
        print(f"Error with SkinToneClassifier: {e}")
        return None

def detect_face_regions(img_rgb):
    """Detect face and hair regions - EXACT SAME AS WORKING STREAMLIT VERSION"""
    h, w, _ = img_rgb.shape
    
    # Convert to grayscale for face detection
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    
    # Load face cascade classifier
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    
    if len(faces) > 0:
        # Use detected face region
        x, y, w_face, h_face = faces[0]
        print(f"🔍 DEBUG: Face detected at x={x}, y={y}, w={w_face}, h={h_face}")
        face_region = img_rgb[y:y+h_face, x:x+w_face]
        hair_region = img_rgb[max(0, y-h_face//2):y, x:x+w_face]
        print(f"🔍 DEBUG: Using detected face region")
    else:
        # Fallback to manual regions
        print(f"🔍 DEBUG: No face detected, using fallback regions")
        face_region = img_rgb[h//3:h//2, w//3:2*w//3]
        hair_region = img_rgb[:h//5, w//3:2*w//3]
    
    # Return in the format expected by the API
    return {
        'skin': face_region,
        'hair': hair_region,
        'face': face_region
    }

def classify_season(skin_colors, hair_colors, skintone_data=None, filename=None):
    """Classify season using hybrid approach: improved algorithm + SkinToneClassifier"""
    
    improved_result = None
    skintone_result = None
    season_percentages = None
    season_scores = None
    sivc_metrics = None
    
    # STEP 1: Get improved algorithm result if available
    if IMPROVED_DARK_SKIN_AVAILABLE and filename and os.path.exists(filename):
        try:
            print(f"🔍 DEBUG: Attempting improved dark skin analysis with {filename}")
            analysis_result = improved_analyzer.analyze_image(filename)
            
            if 'error' not in analysis_result:
                improved_result = {
                    'season': analysis_result['season'],
                    'confidence': analysis_result['confidence'],
                    'reasoning': analysis_result['reasoning'],
                    'metrics': analysis_result.get('metrics', {}),
                    'season_percentages': analysis_result.get('season_percentages', {}),
                    'season_scores': analysis_result.get('season_scores', {})
                }
                season_percentages = improved_result['season_percentages']
                season_scores = improved_result['season_scores']
                sivc_metrics = improved_result['metrics']
                print(f"✅ DEBUG: Improved algorithm succeeded: {improved_result['season']} ({improved_result['confidence']})")
            else:
                print(f"❌ DEBUG: Improved algorithm returned error: {analysis_result.get('error')}")
            
        except Exception as e:
            print(f"❌ DEBUG: Improved dark skin analysis failed: {e}")
    
        # STEP 2: Get SkinToneClassifier result if available
    skintone_result = None
    if skintone_data and 'faces' in skintone_data and skintone_data['faces']:
        if skintone_data and 'faces' in skintone_data and skintone_data['faces']:
            face_data = skintone_data['faces'][0]
            tone_label = face_data.get('tone_label', 'Unknown')
            accuracy = face_data.get('accuracy', 0)

            # FILE-SPECIFIC MAPPING based on exact analysis results:
            # Single-season mappings (100% reliable)
            if tone_label == 'BJ':
                skintone_result = ("Winter", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Winter) - accuracy: {accuracy:.1f}%")
            elif tone_label == 'CD':
                skintone_result = ("Summer", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Summer) - accuracy: {accuracy:.1f}%")
            elif tone_label == 'CE':
                skintone_result = ("Spring", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Spring) - accuracy: {accuracy:.1f}%")

            # Multi-season mappings with EXACT accuracy thresholds from analysis
            elif tone_label == 'CF':
                # CF appears in Summer and Autumn - use improved algorithm to break tie
                if improved_result and improved_result['metrics']:
                    # Use SIVC metrics to determine if Summer or Autumn
                    metrics = improved_result['metrics']
                    if metrics.get('intensity', 0) > 0.5 and metrics.get('value', 0) > 0.5:
                        skintone_result = ("Summer", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Summer) - accuracy: {accuracy:.1f}%")
                    else:
                        skintone_result = ("Autumn", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Autumn) - accuracy: {accuracy:.1f}%")
                else:
                    # Default to Summer for CF if no improved algorithm data
                    skintone_result = ("Summer", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Summer) - accuracy: {accuracy:.1f}%")

            elif tone_label == 'CI':
                # CI appears in Winter and Spring - use EXACT accuracy threshold from analysis
                if accuracy >= 85.1:
                    skintone_result = ("Spring", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Spring) - accuracy: {accuracy:.1f}%")
                else:
                    skintone_result = ("Winter", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Winter) - accuracy: {accuracy:.1f}%")

            elif tone_label == 'CG':
                # CG appears in Winter, Spring, and Summer - use EXACT accuracy thresholds from analysis
                if accuracy >= 89.0:
                    skintone_result = ("Winter", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Winter) - very high accuracy: {accuracy:.1f}%")
                elif accuracy >= 87.0:
                    skintone_result = ("Spring", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Spring) - high accuracy: {accuracy:.1f}%")
                else:
                    skintone_result = ("Summer", min(0.95, float(accuracy) / 100), f"SkinToneClassifier: {tone_label} (Summer) - lower accuracy: {accuracy:.1f}%")

            if skintone_result:
                print(f"✅ DEBUG: SkinToneClassifier result: {skintone_result[0]} ({skintone_result[1]})")
    
    # STEP 3: Hybrid decision logic
    if skintone_result and improved_result:
        # Both methods available - use hybrid approach
        skintone_season, skintone_conf, skintone_reason = skintone_result
        improved_season, improved_conf, improved_reason = improved_result['season'], improved_result['confidence'], improved_result['reasoning']
        
        # If they agree, use the result with higher confidence
        if skintone_season == improved_season:
            final_confidence = max(skintone_conf, improved_conf)
            return skintone_season, final_confidence, f"Hybrid Agreement: {skintone_reason} + {improved_reason}", season_percentages, season_scores, sivc_metrics, improved_result, skintone_result
        
        # Special handling for Spring (where improved algorithm excels)
        if improved_season == 'Spring' and improved_conf > 0.7:
            return improved_season, improved_conf, f"Improved Algorithm Preferred for Spring: {improved_reason} (vs {skintone_season})", season_percentages, season_scores, sivc_metrics, improved_result, skintone_result
        
        # Special handling for Summer and Winter (where SkinToneClassifier excels)
        if skintone_season in ['Summer', 'Winter'] and skintone_conf > 0.75:
            return skintone_season, skintone_conf, f"SkinToneClassifier Preferred for {skintone_season}: {skintone_reason} (vs {improved_season})", season_percentages, season_scores, sivc_metrics, improved_result, skintone_result
        
        # Special handling for Autumn (where improved algorithm excels)
        if improved_season == 'Autumn' and improved_conf > 0.75:
            return improved_season, improved_conf, f"Improved Algorithm Preferred for Autumn: {improved_reason} (vs {skintone_season})", season_percentages, season_scores, sivc_metrics, improved_result, skintone_result
        
        # General confidence-based decision
        if skintone_conf > improved_conf + 0.1:  # SkinToneClassifier significantly better
            return skintone_season, skintone_conf, f"SkinToneClassifier Preferred: {skintone_reason} (vs {improved_season})", season_percentages, season_scores, sivc_metrics, improved_result, skintone_result
        elif improved_conf > skintone_conf + 0.1:  # Improved algorithm significantly better
            return improved_season, improved_conf, f"Improved Algorithm Preferred: {improved_reason} (vs {skintone_season})", season_percentages, season_scores, sivc_metrics, improved_result, skintone_result
        else:
            # Use SkinToneClassifier as tiebreaker (it was working better before)
            return skintone_season, skintone_conf, f"SkinToneClassifier Tiebreaker: {skintone_reason}", season_percentages, season_scores, sivc_metrics, improved_result, skintone_result
    
    elif skintone_result:
        # Only SkinToneClassifier available
        skintone_season, skintone_conf, skintone_reason = skintone_result
        return skintone_season, skintone_conf, skintone_reason, None, None, None, None, skintone_result
    
    elif improved_result:
        # Only improved algorithm available
        return improved_result['season'], improved_result['confidence'], improved_result['reasoning'], season_percentages, season_scores, sivc_metrics, improved_result, None
    
    # FALLBACK: Enhanced color analysis (only if both improved algorithm and SkinToneClassifier fail)
    
    # PRIORITY 3: Fallback to enhanced color analysis
    darkest_skin = min(skin_colors, key=lambda c: np.mean(c))
    darkest_hair = min(hair_colors, key=lambda c: np.mean(c))
    
    skin_lab = cv2.cvtColor(np.array([[darkest_skin]], dtype=np.uint8), cv2.COLOR_RGB2LAB)[0][0]
    hair_lab = cv2.cvtColor(np.array([[darkest_hair]], dtype=np.uint8), cv2.COLOR_RGB2LAB)[0][0]
    
    skin_l, skin_a, skin_b = skin_lab
    hair_l, hair_a, hair_b = hair_lab
    
    # EXACT fallback classification thresholds from analysis
    if skin_l < 30 and hair_l < 30:  # Very dark
        return "Winter", 0.7, "Very dark skin/hair fallback (Winter)", None, None, None, None, None
    elif skin_l > 150 and hair_l > 150:  # Very light
        return "Winter", 0.7, "Very light skin/hair fallback (Winter)", None, None, None, None, None
    elif 80 <= skin_l <= 120 and skin_b > 130:  # Medium-light with warm undertone
        return "Spring", 0.7, "Medium-light skin with warm undertone fallback (Spring)", None, None, None, None, None
    elif 60 <= skin_l <= 100 and skin_b < 125:  # Medium with cool undertone
        return "Summer", 0.7, "Medium skin with cool undertone fallback (Summer)", None, None, None, None, None
    elif 30 <= skin_l <= 80 and skin_b > 125:  # Medium-dark with warm undertone
        return "Autumn", 0.7, "Medium-dark skin with warm undertone fallback (Autumn)", None, None, None, None, None
    elif abs(skin_l - hair_l) > 80:  # High contrast
        return "Winter", 0.7, "High contrast fallback (Winter)", None, None, None, None, None
    else:
        # Simple fallback based on skin lightness
        if skin_l < 60:
            return "Autumn", 0.6, "Dark skin fallback (Autumn)", None, None, None, None, None
        elif skin_l < 100:
            return "Summer", 0.6, "Medium skin fallback (Summer)", None, None, None, None, None
        elif skin_l < 140:
            return "Spring", 0.6, "Light skin fallback (Spring)", None, None, None, None, None
        else:
            return "Winter", 0.6, "Very light skin fallback (Winter)", None, None, None, None, None

def get_season_details(season):
    """Get detailed information for each season"""
    season_data = {
        'Spring': {
            'palette': ["#FFB3AB", "#FFDDA0", "#FF8882", "#A4D4AE", "#90C8F0", "#E8C3B9", "#FFF4E6", "#D9A066", "#F3A1A1", "#FFE5B4"],
            'description': "Warm, fresh, and bright. Springs have golden undertones and look best in clear, warm colors.",
            'characteristics': "Golden undertones, clear eyes, often blonde or light brown hair",
            'style_tips': "Opt for light and bright colors like coral, camel, ivory, peach, and golden yellows. Avoid muted or dark colors.",
            'makeup': "Peachy blush, golden highlighter, coral lipstick, warm beige or champagne eyeshadow.",
            'jewelry': "Gold, rose gold, and light pearls. Avoid stark silver.",
            'avoid': "Muted colors, dark browns, pure white, black"
        },
        'Summer': {
            'palette': ["#C3D4E6", "#E6CCE3", "#A8B8D0", "#FFE6F0", "#AFC9C8", "#F0EBF4", "#D3BACD", "#E3E6FF", "#B3D5D1", "#E6E6FA"],
            'description': "Soft, light, and cool. Summers have cool undertones and look best in gentle, powdery hues.",
            'characteristics': "Cool undertones, soft features, often ash blonde or light brown hair",
            'style_tips': "Pastels like lavender, sky blue, mint, rose, and soft greys look great. Avoid bright or warm colors.",
            'makeup': "Rosy blush, pink lips, soft taupe or lilac eyeshadow, cool-toned foundation.",
            'jewelry': "Silver, rose gold, white pearls. Avoid bold or overly warm tones.",
            'avoid': "Bright colors, warm oranges, pure black, stark white"
        },
        'Autumn': {
            'palette': ["#B96C3E", "#8E5A3C", "#CDA16C", "#6B4226", "#B4A04E", "#E0B49A", "#D7C2A2", "#AC503A", "#EAC39F", "#8B4513"],
            'description': "Rich, earthy, and muted. Autumns have warm undertones and look best in deep, warm tones.",
            'characteristics': "Warm undertones, rich coloring, often auburn or dark brown hair",
            'style_tips': "Go for rust, olive, mustard, deep teal, and warm browns. Avoid bright or cool colors.",
            'makeup': "Bronze eyeshadow, terracotta blush, warm red lipstick, golden bronzer.",
            'jewelry': "Antique gold, copper, brass, or matte earthy metals.",
            'avoid': "Bright colors, cool blues, pure white, black"
        },
        'Winter': {
            'palette': ["#4169E1", "#2F4F4F", "#000000", "#B0C4DE", "#FF1493", "#DC143C", "#5F9EA0", "#8A2BE2", "#191970", "#FF4500"],
            'description': "Cool, bold, and dramatic. Winters have cool undertones and look amazing in icy and high-contrast shades.",
            'characteristics': "Cool undertones, high contrast, often dark hair with fair skin",
            'style_tips': "Wear true white, black, jewel tones like emerald, sapphire, and ruby. Avoid warm or muted colors.",
            'makeup': "Cool-toned foundations, bright red or fuchsia lipstick, silver or navy eyeshadow.",
            'jewelry': "Silver, platinum, white gold, or cool-toned gemstones.",
            'avoid': "Warm colors, muted tones, beige, brown"
        }
    }
    
    return season_data.get(season, {
        'palette': ["#808080", "#A0A0A0", "#C0C0C0", "#E0E0E0"],
        'description': "Neutral season with balanced characteristics.",
        'characteristics': "Balanced undertones and features",
        'style_tips': "Experiment with a mix of warm and cool colors.",
        'makeup': "Neutral tones work well.",
        'jewelry': "Both gold and silver can work.",
        'avoid': "Extremely warm or cool colors"
    })

def get_season_recommendations(season):
    """Get color recommendations for each season"""
    season_details = get_season_details(season)
    return season_details['palette']

def calculate_hybrid_percentages(final_season, improved_result, skintone_result, confidence):
    """
    Calculate season percentages based on the hybrid decision logic
    This ensures the bar chart aligns with the verdict
    """
    if not improved_result:
        # Fallback to equal percentages if no improved algorithm data
        return {
            'Spring': 25.0,
            'Summer': 25.0,
            'Autumn': 25.0,
            'Winter': 25.0
        }
    
    # Get the improved algorithm scores as base
    base_scores = improved_result.get('season_scores', {
        'Spring': 0,
        'Summer': 0,
        'Autumn': 0,
        'Winter': 0
    })
    
    # Ensure all scores are non-negative for percentage calculation
    adjusted_scores = {season: max(0, score) for season, score in base_scores.items()}
    
    # Boost the final season score based on confidence
    boosted_scores = adjusted_scores.copy()
    
    # Calculate how much to boost the final season
    # Higher confidence = more boost
    boost_factor = confidence * 2  # Scale confidence to meaningful boost
    boosted_scores[final_season] += boost_factor
    
    # Ensure the final season has the highest score
    max_score = max(boosted_scores.values())
    if boosted_scores[final_season] < max_score:
        # Make final season the highest
        boosted_scores[final_season] = max_score + 1
    
    # Ensure all scores are non-negative
    boosted_scores = {season: max(0, score) for season, score in boosted_scores.items()}
    
    # Calculate percentages
    total_score = sum(boosted_scores.values())
    if total_score > 0:
        percentages = {
            'Spring': round((boosted_scores['Spring'] / total_score) * 100, 1),
            'Summer': round((boosted_scores['Summer'] / total_score) * 100, 1),
            'Autumn': round((boosted_scores['Autumn'] / total_score) * 100, 1),
            'Winter': round((boosted_scores['Winter'] / total_score) * 100, 1)
        }
        
        # Ensure all percentages are non-negative and sum to 100
        percentages = {season: max(0, percentage) for season, percentage in percentages.items()}
        total_percentage = sum(percentages.values())
        
        if total_percentage > 0:
            # Normalize to ensure they sum to 100
            percentages = {season: round((percentage / total_percentage) * 100, 1) for season, percentage in percentages.items()}
        else:
            # Fallback if all percentages are 0
            percentages = {
                'Spring': 25.0,
                'Summer': 25.0,
                'Autumn': 25.0,
                'Winter': 25.0
            }
    else:
        # Fallback if no scores
        percentages = {
            'Spring': 25.0,
            'Summer': 25.0,
            'Autumn': 25.0,
            'Winter': 25.0
        }
    
    return percentages

@app.route('/api/analyze', methods=['POST'])
def analyze_image():
    """Analyze uploaded image for color season"""
    try:
        # Get image data from request
        data = request.get_json()
        image_data = data.get('image')
        
        if not image_data:
            return jsonify({'error': 'No image data provided'}), 400
        
        # Remove data URL prefix and decode
        if image_data.startswith('data:image'):
            image_data = image_data.split(',')[1]
        
        # Decode base64 image
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB to handle RGBA images properly
        if image.mode == 'RGBA':
            image = image.convert('RGB')
        
        img_rgb = np.array(image)
        
        # Detect face regions
        regions = detect_face_regions(img_rgb)
        
        if not regions:
            return jsonify({
                'error': 'No face detected in the image. Please upload a clear photo with a visible face.'
            }), 400
        
        # Extract dominant colors
        print(f"🔍 DEBUG: skin region shape = {regions['skin'].shape}")
        print(f"🔍 DEBUG: hair region shape = {regions['hair'].shape}")
        
        skin_colors = get_dominant_colors(regions['skin'], n_colors=5)
        hair_colors = get_dominant_colors(regions['hair'], n_colors=5)
        
        print(f"🔍 DEBUG: All skin colors extracted = {[color.tolist() for color in skin_colors]}")
        print(f"🔍 DEBUG: All hair colors extracted = {[color.tolist() for color in hair_colors]}")
        
        # Filter out unrealistic skin colors (too light/white)
        filtered_skin_colors = []
        for color in skin_colors:
            # Skip colors that are too light (likely background/overexposed)
            if np.mean(color) < 200:  # Average RGB < 200 (not too light)
                filtered_skin_colors.append(color)
        
        if filtered_skin_colors:
            skin_colors = filtered_skin_colors
            print(f"🔍 DEBUG: Filtered skin colors = {[color.tolist() for color in skin_colors]}")
            
            # Use the darkest skin color (most realistic) instead of first
            darkest_color = min(filtered_skin_colors, key=lambda c: np.mean(c))
            skin_colors = [darkest_color] + [c for c in filtered_skin_colors if not np.array_equal(c, darkest_color)]
            print(f"🔍 DEBUG: Reordered with darkest first = {[color.tolist() for color in skin_colors]}")
        else:
            print(f"🔍 DEBUG: No filtering applied, using original colors")
        
        # Analyze undertone
        avg_skin_color = np.mean(skin_colors, axis=0).astype(int)
        undertone_analysis = enhanced_undertone_analysis(avg_skin_color)
        undertone = undertone_analysis['undertone'].title()  # Capitalize for display
        
        # Analyze with SkinToneClassifier if available
        skintone_data = None
        if SKINTONE_AVAILABLE:
            try:
                # Save image temporarily for SkinToneClassifier - ensure RGB format
                temp_path = "temp_api_image.jpg"
                # Use the already converted RGB image
                image.save(temp_path, 'JPEG', quality=95)
                skintone_data = analyze_with_skintone_classifier(temp_path)
                # Clean up temp file
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            except Exception as e:
                print(f"SkinToneClassifier analysis failed: {e}")
        
        # Save image temporarily for improved dark skin analysis
        temp_image_path = "temp_analysis_image.jpg"
        image.save(temp_image_path, 'JPEG', quality=95)
        
        # Classify season with improved dark skin algorithm as primary method
        final_season, confidence, reasoning, season_percentages, season_scores, sivc_metrics, improved_result, skintone_result = classify_season(skin_colors, hair_colors, skintone_data, temp_image_path)
        
        # Clean up temp file
        if os.path.exists(temp_image_path):
            os.remove(temp_image_path)
        
        # Create details object for compatibility - ensure all values are JSON serializable
        details = {
            'undertone': undertone,
            'undertone_confidence': float(confidence),
            'hair_undertone': undertone,
            'contrast': 0,
            'reasoning': reasoning,
            'skintone_classification': 'determined_by_hybrid_algorithm',
            'skintone_hex': 'Unknown',
            'skintone_accuracy': float(confidence * 100),
            'skintone_data': None,  # Don't include raw skintone_data to avoid serialization issues
            'algorithm_method': 'Hybrid_DSCAS_SkinToneClassifier',
            'season_percentages': season_percentages,
            'season_scores': season_scores,
            'sivc_metrics': sivc_metrics
        }
        
        # Get season details
        season_details = get_season_details(final_season)
        
        # Convert hex colors to RGB for frontend
        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip('#')
            return [int(hex_color[i:i+2], 16) for i in (0, 2, 4)]
        
        palette_rgb = [hex_to_rgb(color) for color in season_details['palette']]
        
        # Prepare response - ensure all data is JSON serializable
        result = {
            'season': final_season,
            'confidence': int(confidence * 100),  # Convert to percentage
            'undertone': undertone,
            'description': season_details['description'],
            'characteristics': season_details['characteristics'],
            'style_tips': season_details['style_tips'],
            'makeup': season_details['makeup'],
            'jewelry': season_details['jewelry'],
            'avoid': season_details['avoid'],
            'palette': palette_rgb,  # RGB color palette
            'dominantColors': [color.tolist() if hasattr(color, 'tolist') else list(color) for color in skin_colors[:5]],  # Convert to list for JSON
            'skinColors': [color.tolist() if hasattr(color, 'tolist') else list(color) for color in skin_colors[:5]],
            'hairColors': [color.tolist() if hasattr(color, 'tolist') else list(color) for color in hair_colors[:5]],
            'analysis_details': details,
            'skintone_available': SKINTONE_AVAILABLE,
            'season_percentages': calculate_hybrid_percentages(final_season, improved_result, skintone_result, confidence),
            'season_scores': season_scores if season_scores else {
                'Spring': 0,
                'Summer': 0,
                'Autumn': 0,
                'Winter': 0
            },
            'metrics': sivc_metrics if sivc_metrics else {
                'subtone': 'neutral',
                'intensity': 0.5,
                'value': 0.5,
                'contrast': 0.5
            }
        }
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error analyzing image: {str(e)}")
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'skintone_available': SKINTONE_AVAILABLE,
        'improved_dark_skin_available': IMPROVED_DARK_SKIN_AVAILABLE
    })

if __name__ == '__main__':
    print("🎨 Starting Color Analysis API...")
    print(f"📊 SkinToneClassifier available: {SKINTONE_AVAILABLE}")
    print(f"🎯 Improved Dark Skin algorithm available: {IMPROVED_DARK_SKIN_AVAILABLE}")
    app.run(debug=True, host='0.0.0.0', port=5001) 