import cv2
import numpy as np
from sklearn.cluster import MiniBatchKMeans
from PIL import Image
import json
import os
from skimage import color

class ImprovedDarkSkinAnalyzer:
    """
    Enhanced color analysis specifically optimized for dark skin tones
    Based on Deep Seasonal Color Analysis System (DSCAS) methodology
    """
    
    def __init__(self):
        # Real reference palettes from DSCAS with actual SIVC metrics vectors
        # Format: [subtone_warm, intensity_high, value_high, contrast_high]
        self.season_palettes = {
            'Spring': {
                'sivc_vector': [1, 1, 1, 1],  # warm, high intensity, high value, high contrast
                'colors': [[28, 46, 112], [60, 137, 188], [126, 174, 53], [115, 189, 168], [101, 61, 126], 
                          [246, 68, 44], [245, 89, 72], [251, 134, 48], [253, 230, 55], [230, 174, 91]],
                'characteristics': ['warm', 'bright', 'clear', 'light']
            },
            'Summer': {
                'sivc_vector': [0, 0, 1, 0],  # cool, low intensity, high value, low contrast
                'colors': [[163, 206, 222], [153, 141, 179], [77, 77, 120], [55, 51, 87], [29, 163, 148],
                          [151, 142, 137], [124, 116, 169], [185, 68, 137], [202, 61, 79], [241, 175, 193]],
                'characteristics': ['cool', 'soft', 'muted', 'light']
            },
            'Autumn': {
                'sivc_vector': [1, 0, 0, 0],  # warm, low intensity, low value, low contrast
                'colors': [[59, 68, 52], [142, 115, 61], [69, 69, 70], [63, 46, 50], [111, 55, 48],
                          [248, 90, 89], [208, 58, 69], [220, 101, 78], [249, 194, 91], [168, 114, 65]],
                'characteristics': ['warm', 'muted', 'deep', 'rich']
            },
            'Winter': {
                'sivc_vector': [0, 1, 0, 1],  # cool, high intensity, low value, high contrast
                'colors': [[255, 246, 107], [26, 21, 22], [47, 27, 76], [55, 118, 179], [254, 249, 237],
                          [18, 15, 6], [214, 50, 49], [158, 23, 76], [220, 49, 95], [39, 100, 14]],
                'characteristics': ['cool', 'bright', 'deep', 'clear']
            }
        }
        
        # Optimized thresholds for SIVC metrics based on ECCV paper insights
        # Summer: [0,0,1,0] - cool, low intensity, high value, low contrast
        # Winter: [0,1,0,1] - cool, high intensity, low value, high contrast
        # Autumn: [1,0,0,0] - warm, low intensity, low value, low contrast
        # Spring: [1,1,1,1] - warm, high intensity, high value, high contrast
        self.thresholds = {
            'intensity': 0.35,  # Lower to better detect Spring (high) and distinguish from Summer (low)
            'value': 0.45,      # Higher to better distinguish Summer (high) from Autumn/Winter (low)
            'contrast': 0.12    # Lower to better detect Spring (high) and distinguish from Summer (low)
        }
    
    def color_distance(self, color1_RGB, color2_RGB):
        """
        Compute CIELab color distance between two RGB colors (DSCAS methodology)
        """
        # Convert RGB to CIELab
        color1_lab = color.rgb2lab(np.array(color1_RGB).reshape(1, 1, 3) / 255.0)
        color2_lab = color.rgb2lab(np.array(color2_RGB).reshape(1, 1, 3) / 255.0)
        
        # Compute Euclidean distance in CIELab space
        return np.linalg.norm(color1_lab - color2_lab)
    
    def analyze_dark_skin_undertone(self, skin_colors):
        """
        Analyze undertone using robust methodology with overtone consideration
        """
        if not skin_colors:
            return "neutral", 0.5
        
        # Analyze all skin colors with multiple color spaces
        warm_scores = []
        cool_scores = []
        neutral_scores = []
        
        for skin_color in skin_colors:
            # Convert to multiple color spaces for comprehensive analysis
            skin_lab = cv2.cvtColor(np.array([[skin_color]], dtype=np.uint8), cv2.COLOR_RGB2LAB)[0][0]
            skin_hsv = cv2.cvtColor(np.array([[skin_color]], dtype=np.uint8), cv2.COLOR_RGB2HSV)[0][0]
            
            l, a, b = skin_lab
            h, s, v = skin_hsv
            r, g, b_rgb = skin_color
            
            # Debug: Print actual LAB values
            # print(f"🔍 DEBUG: Skin color RGB={skin_color}, LAB=({l:.1f}, {a:.1f}, {b:.1f}), HSV=({h:.1f}, {s:.1f}, {v:.1f})")
            
            warm_score = 0
            cool_score = 0
            neutral_score = 0
            
            # Method 1: LAB color space analysis (most accurate for undertones)
            # Corrected thresholds based on actual observed values (130-150 range)
            # Enhanced for better cool undertone detection in light-medium skin tones
            if a > 145:  # More red (warm)
                warm_score += 1.5
            elif a > 140:  # Moderately red (warm)
                warm_score += 1.0
            elif a < 135:  # Less red (cool)
                cool_score += 1.5  # Increased cool score
            elif a < 130:  # Very green (cool)
                cool_score += 2.0  # Increased cool score
            
            if b > 145:  # More yellow (warm)
                warm_score += 1.5
            elif b > 140:  # Moderately yellow (warm)
                warm_score += 1.0
            elif b < 135:  # Less yellow (cool)
                cool_score += 1.5  # Increased cool score
            elif b < 130:  # Very blue (cool)
                cool_score += 2.0  # Increased cool score
            
            # New: Enhanced cool detection for light-medium skin tones (based on South Asian chart)
            if l > 150:  # Light skin
                if a < 140:  # Less red in light skin = cool
                    cool_score += 1.0
                if b < 140:  # Less yellow in light skin = cool
                    cool_score += 1.0
            
            # Method 2: HSV color space analysis (good for overtone detection)
            # Hue analysis: red/yellow = warm, blue/green = cool
            if 0 <= h <= 30 or 150 <= h <= 180:  # Red/Yellow hues (warm)
                warm_score += 0.5
            elif 90 <= h <= 150:  # Green/Blue hues (cool)
                cool_score += 0.5
            
            # Method 3: RGB ratio analysis (additional validation)
            # Red vs Blue ratio: higher red = warm, higher blue = cool
            if r > 0 and b_rgb > 0:
                red_blue_ratio = r / b_rgb
                if red_blue_ratio > 1.3:  # More red than blue
                    warm_score += 0.5
                elif red_blue_ratio < 0.8:  # More blue than red
                    cool_score += 0.5
            
            # Method 4: Saturation and Value consideration
            # High saturation often indicates more pronounced undertone
            if s > 100:  # High saturation
                if warm_score > cool_score:
                    warm_score += 0.3
                elif cool_score > warm_score:
                    cool_score += 0.3
            
            # Method 5: Relative analysis within the color
            # Compare a* and b* channels to determine dominant undertone
            if abs(a - b) > 5:  # Significant difference between channels (adjusted for 130-150 range)
                if a > b:  # More red than yellow
                    if a > 143:  # High red = warm (adjusted for 130-150 range)
                        warm_score += 0.5
                    else:  # Low red = cool
                        cool_score += 0.5
                else:  # More yellow than red
                    if b > 143:  # High yellow = warm (adjusted for 130-150 range)
                        warm_score += 0.5
                    else:  # Low yellow = cool
                        cool_score += 0.5
            
            # Neutral score calculation
            if abs(warm_score - cool_score) < 0.5:
                neutral_score = 1.0
            
            warm_scores.append(warm_score)
            cool_scores.append(cool_score)
            neutral_scores.append(neutral_score)
        
        # Aggregate scores across all skin colors
        avg_warm = sum(warm_scores) / len(warm_scores)
        avg_cool = sum(cool_scores) / len(cool_scores)
        avg_neutral = sum(neutral_scores) / len(neutral_scores)
        
        print(f"🔍 DEBUG: Robust undertone analysis - avg_warm: {avg_warm:.2f}, avg_cool: {avg_cool:.2f}, avg_neutral: {avg_neutral:.2f}")
        
        # Determine undertone with more sophisticated logic
        if avg_neutral > 0.5:  # High neutral score
            return "neutral", 0.5
        elif avg_warm > avg_cool + 0.2:  # Clear warm preference (lowered from 0.3)
            return "warm", min(1.0, avg_warm / 3.0)
        elif avg_cool > avg_warm + 0.2:  # Clear cool preference (lowered from 0.3)
            return "cool", min(1.0, avg_cool / 3.0)
        else:
            # Close call - use additional heuristics
            if avg_warm > avg_cool:
                return "warm", min(1.0, avg_warm / 3.0)
            else:
                return "cool", min(1.0, avg_cool / 3.0)
    
    def calculate_dark_skin_metrics(self, skin_colors, hair_colors):
        """
        Calculate SIVC metrics using real DSCAS methodology
        """
        if not skin_colors or not hair_colors:
            return {"subtone": "neutral", "intensity": 0.5, "value": 0.5, "contrast": 0.5}
        
        # Use the darkest skin color for analysis (most representative)
        darkest_skin = min(skin_colors, key=lambda c: np.mean(c))
        darkest_hair = min(hair_colors, key=lambda c: np.mean(c))
        
        # Convert to HSV for analysis (same as DSCAS)
        skin_color_array = np.array([[darkest_skin]], dtype=np.uint8)
        hair_color_array = np.array([[darkest_hair]], dtype=np.uint8)
        
        skin_hsv = cv2.cvtColor(skin_color_array, cv2.COLOR_RGB2HSV)[0][0]
        hair_hsv = cv2.cvtColor(hair_color_array, cv2.COLOR_RGB2HSV)[0][0]
        
        # Calculate SIVC metrics (exact DSCAS methodology)
        # Subtone (S): Determined by undertone analysis
        undertone, _ = self.analyze_dark_skin_undertone(skin_colors)
        
        # Intensity (I): Skin color saturation (same as DSCAS)
        intensity = skin_hsv[1] / 255.0  # Normalize saturation to [0,1]
        
        # Value (V): Overall brightness of skin and hair (same as DSCAS)
        # For dark skin, we focus on skin value primarily
        value = skin_hsv[2] / 255.0  # Normalize value to [0,1]
        
        # Contrast (C): Brightness difference between hair and skin (same as DSCAS)
        contrast = abs(float(skin_hsv[2]) - float(hair_hsv[2])) / 255.0
        
        return {
            "subtone": undertone,
            "intensity": float(intensity),
            "value": float(value),
            "contrast": float(contrast)
        }
    
    def classify_dark_skin_season(self, metrics, skin_colors, hair_colors):
        """
        Season classification using improved methodology with season-specific adjustments
        """
        # Get raw metrics for detailed analysis
        intensity = metrics["intensity"]
        value = metrics["value"]
        contrast = metrics["contrast"]
        undertone = metrics["subtone"]
        
        # Debug: Print raw metrics
        print(f"🔍 DEBUG: Raw metrics - intensity: {intensity:.3f}, value: {value:.3f}, contrast: {contrast:.3f}, undertone: {undertone}")
        
        # Season-specific logic based on ECCV paper insights
        # Even when undertone is "warm", we can distinguish Spring vs Summer vs Autumn
        
        # Spring characteristics: high intensity, high value, high contrast
        # Balanced approach - True Spring is rare among South Asians but exists in other populations
        spring_score = 0
        if intensity > 0.35: spring_score += 2  # High intensity (back to original threshold)
        if value > 0.45: spring_score += 2      # High value (back to original threshold)
        if contrast > 0.12: spring_score += 2   # High contrast (back to original threshold)
        if undertone == "warm": spring_score += 1  # Warm undertone
        # Additional Spring checks based on South Asian insights (moderate penalties)
        if value > 0.6: spring_score += 1       # Very high value (light golden-beige/peach)
        if intensity > 0.5: spring_score += 1   # Very high intensity (clear, radiant)
        # Moderate penalty for Autumn-like characteristics
        if value < 0.3: spring_score -= 2       # Moderate penalty for very low value
        if intensity < 0.25: spring_score -= 2  # Moderate penalty for very low intensity
        
        # Summer characteristics: low intensity, moderate value, low contrast (even with warm undertone)
        summer_score = 0
        # Make Summer much more specific - avoid overlap with Winter
        if intensity < 0.25: summer_score += 2  # Very low intensity (not just < 0.35)
        if 0.4 < value < 0.6: summer_score += 2  # Moderate value range (not just > 0.35)
        if contrast < 0.08: summer_score += 2   # Very low contrast (not just < 0.12)
        if undertone == "cool": summer_score += 1  # Reduced from +2 to +1
        # More specific Summer characteristics (reduced overlap with Winter)
        if intensity < 0.2: summer_score += 1  # Extremely low intensity
        # Tightened: Only light-medium cool tones (more specific)
        if 0.45 < value < 0.55 and undertone == "cool" and intensity < 0.25: summer_score += 1  # Very specific Summer pattern
        # Removed broad conditions that could apply to Winter
        # Removed: if value > 0.6 and intensity < 0.3: summer_score += 1  # Too broad
        # Removed: if 0.3 < value < 0.6 and intensity < 0.3 and undertone == "warm": summer_score += 1  # Too broad
        
        # Autumn characteristics: low intensity, low value, low contrast
        # Common among South Asians: Warm Autumn, Soft Autumn, Deep Autumn
        autumn_score = 0
        if intensity < 0.35: autumn_score += 2  # Low intensity (doubled importance)
        if value < 0.45: autumn_score += 2      # Low value (doubled importance)
        if contrast < 0.12: autumn_score += 2   # Low contrast (doubled importance)
        if undertone == "warm": autumn_score += 2  # Warm undertone (doubled importance)
        if value < 0.25: autumn_score += 1      # Very low value (additional Autumn characteristic)
        if intensity > 0.25: autumn_score -= 1  # Penalty for higher intensity (Summer-like)
        # Additional Autumn checks based on South Asian insights
        if 0.3 < value < 0.5 and intensity < 0.4: autumn_score += 1  # Medium value, low intensity (Soft Autumn)
        if value < 0.35 and undertone == "warm": autumn_score += 1   # Low value + warm (Warm Autumn)
        
        # Winter characteristics: high intensity, low value, high contrast
        winter_score = 0
        if intensity > 0.35: winter_score += 2  # High intensity (doubled)
        if value < 0.45: winter_score += 2      # Low value (doubled)
        if contrast > 0.12: winter_score += 2   # High contrast (doubled)
        if undertone == "cool": winter_score += 2  # Cool undertone bonus (doubled)
        # Additional Winter checks (strengthened)
        if intensity > 0.5: winter_score += 2   # Very high intensity (doubled)
        if value < 0.3: winter_score += 2       # Very low value (doubled)
        if contrast > 0.2: winter_score += 2    # Very high contrast (doubled)
        # Strong Winter patterns (more specific)
        if intensity > 0.4 and value < 0.4 and contrast > 0.15: winter_score += 2  # Strong Winter pattern (doubled)
        # Additional Winter dominance for clear Winter characteristics
        if intensity > 0.45 and value < 0.35 and contrast > 0.18: winter_score += 1  # Very strong Winter
        # New: Specific Winter pattern that was being misclassified as Summer
        if intensity > 0.3 and value < 0.5 and contrast > 0.1 and undertone == "cool": winter_score += 2  # Cool Winter pattern
        
        print(f"🔍 DEBUG: Season scores - Spring: {spring_score}, Summer: {summer_score}, Autumn: {autumn_score}, Winter: {winter_score}")
        
        # Find best season
        season_scores = {
            'Spring': spring_score,
            'Summer': summer_score,
            'Autumn': autumn_score,
            'Winter': winter_score
        }
        
        best_season = max(season_scores, key=season_scores.get)
        best_score = season_scores[best_season]
        
        # Calculate confidence based on score strength
        max_possible_score = 13  # Corrected maximum possible score
        confidence = min(1.0, max(0.6, best_score / max_possible_score))  # Cap at 100%
        
        # Calculate season percentages
        total_score = sum(season_scores.values())
        if total_score > 0:
            # Ensure all scores are non-negative for percentage calculation
            adjusted_scores = {season: max(0, score) for season, score in season_scores.items()}
            adjusted_total = sum(adjusted_scores.values())
            
            if adjusted_total > 0:
                season_percentages = {
                    'Spring': round((adjusted_scores['Spring'] / adjusted_total) * 100, 1),
                    'Summer': round((adjusted_scores['Summer'] / adjusted_total) * 100, 1),
                    'Autumn': round((adjusted_scores['Autumn'] / adjusted_total) * 100, 1),
                    'Winter': round((adjusted_scores['Winter'] / adjusted_total) * 100, 1)
                }
                
                # Ensure all percentages are non-negative and sum to 100
                season_percentages = {season: max(0, percentage) for season, percentage in season_percentages.items()}
                total_percentage = sum(season_percentages.values())
                
                if total_percentage > 0:
                    # Normalize to ensure they sum to 100
                    season_percentages = {season: round((percentage / total_percentage) * 100, 1) for season, percentage in season_percentages.items()}
                else:
                    # Fallback if all percentages are 0
                    season_percentages = {
                        'Spring': 25.0,
                        'Summer': 25.0,
                        'Autumn': 25.0,
                        'Winter': 25.0
                    }
            else:
                # Fallback if all scores are 0 or negative
                season_percentages = {
                    'Spring': 25.0,
                    'Summer': 25.0,
                    'Autumn': 25.0,
                    'Winter': 25.0
                }
        else:
            # Fallback if no scores
            season_percentages = {
                'Spring': 25.0,
                'Summer': 25.0,
                'Autumn': 25.0,
                'Winter': 25.0
            }
        
        print(f"🔍 DEBUG: Best season: {best_season} (score: {best_score}, confidence: {confidence:.3f})")
        print(f"🔍 DEBUG: Season percentages: {season_percentages}")
        
        # Generate reasoning based on metrics
        reasoning = self.generate_season_reasoning(metrics, best_season)
        
        return best_season, confidence, reasoning, season_percentages
    
    def compute_sivc_vector(self, metrics):
        """
        Compute binary SIVC vector from metrics using DSCAS thresholds
        """
        subtone_warm = 1 if metrics["subtone"] == "warm" else 0
        intensity_high = 1 if metrics["intensity"] > self.thresholds["intensity"] else 0
        value_high = 1 if metrics["value"] > self.thresholds["value"] else 0
        contrast_high = 1 if metrics["contrast"] > self.thresholds["contrast"] else 0
        
        return [subtone_warm, intensity_high, value_high, contrast_high]
    
    def generate_season_reasoning(self, metrics, season):
        """
        Generate detailed reasoning for season classification
        """
        undertone = metrics["subtone"]
        intensity = metrics["intensity"]
        value = metrics["value"]
        contrast = metrics["contrast"]
        
        reasoning_parts = []
        
        # Undertone reasoning
        if undertone == "warm":
            reasoning_parts.append("warm undertone")
        elif undertone == "cool":
            reasoning_parts.append("cool undertone")
        else:
            reasoning_parts.append("neutral undertone")
        
        # Intensity reasoning
        if intensity > self.thresholds["intensity"]:
            reasoning_parts.append("high intensity/saturation")
        else:
            reasoning_parts.append("low intensity/muted tones")
        
        # Value reasoning
        if value > self.thresholds["value"]:
            reasoning_parts.append("high value/brightness")
        else:
            reasoning_parts.append("low value/darkness")
        
        # Contrast reasoning
        if contrast > self.thresholds["contrast"]:
            reasoning_parts.append("high contrast")
        else:
            reasoning_parts.append("low contrast")
        
        return f"DSCAS Analysis: {', '.join(reasoning_parts)} → {season}"
    
    def extract_dominant_colors(self, image_path, n_colors=5):
        """
        Extract dominant colors from image using improved face detection and skin color filtering
        """
        try:
            image = cv2.imread(image_path)
            if image is None:
                return [], []
            
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Try to detect face first
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            skin_colors = []
            hair_colors = []
            
            if len(faces) > 0:
                # Use detected face region
                x, y, w, h = faces[0]
                face_region = image[y:y+h, x:x+w]
                
                # Extract skin colors from face region with filtering
                face_pixels = face_region.reshape((-1, 3))
                if len(face_pixels) > 0:
                    # Filter for realistic skin colors
                    filtered_pixels = []
                    for pixel in face_pixels:
                        r, g, b = pixel
                        # Stricter skin color filtering
                        if r > 60 and g > 40 and b > 30:  # Higher minimum RGB values
                            if abs(r - g) < 30 and abs(g - b) < 30:  # Even less saturated
                                if r < 220 and g < 200 and b < 180:  # Not too bright
                                    lab = cv2.cvtColor(np.array([[pixel]], dtype=np.uint8), cv2.COLOR_RGB2LAB)[0][0]
                                    l, a, b_lab = lab
                                    hsv = cv2.cvtColor(np.array([[pixel]], dtype=np.uint8), cv2.COLOR_RGB2HSV)[0][0]
                                    h, s, v = hsv
                                    # Stricter LAB and HSV filtering
                                    if 8 <= a <= 22 and 10 <= b_lab <= 22 and 20 <= s <= 140 and v > 50:
                                        filtered_pixels.append(pixel)
                    
                    if len(filtered_pixels) > 10:
                        filtered_pixels = np.array(filtered_pixels)
                        clt_skin = MiniBatchKMeans(n_clusters=min(3, len(filtered_pixels)), random_state=42)
                        clt_skin.fit(filtered_pixels)
                        skin_colors = clt_skin.cluster_centers_.astype(int).tolist()
                    else:
                        # Fallback: apply LAB filtering to all face pixels
                        lab_filtered_pixels = []
                        for pixel in face_pixels:
                            lab = cv2.cvtColor(np.array([[pixel]], dtype=np.uint8), cv2.COLOR_RGB2LAB)[0][0]
                            l, a, b_lab = lab
                            if 5 <= a <= 25 and 5 <= b_lab <= 25:  # Natural skin tone range
                                lab_filtered_pixels.append(pixel)
                        
                        if len(lab_filtered_pixels) > 5:
                            lab_filtered_pixels = np.array(lab_filtered_pixels)
                            clt_skin = MiniBatchKMeans(n_clusters=min(3, len(lab_filtered_pixels)), random_state=42)
                            clt_skin.fit(lab_filtered_pixels)
                            skin_colors = clt_skin.cluster_centers_.astype(int).tolist()
                        else:
                            # Final fallback: use all face pixels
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
                # Fallback: use entire image with clustering and skin filtering
                pixels = image.reshape((-1, 3))
                
                # Filter for potential skin colors
                skin_candidates = []
                for pixel in pixels:
                    r, g, b = pixel
                    # Stricter skin color filtering
                    if r > 60 and g > 40 and b > 30:
                        if abs(r - g) < 30 and abs(g - b) < 30:
                            if r < 220 and g < 200 and b < 180:
                                lab = cv2.cvtColor(np.array([[pixel]], dtype=np.uint8), cv2.COLOR_RGB2LAB)[0][0]
                                l, a, b_lab = lab
                                hsv = cv2.cvtColor(np.array([[pixel]], dtype=np.uint8), cv2.COLOR_RGB2HSV)[0][0]
                                h, s, v = hsv
                                if 8 <= a <= 22 and 10 <= b_lab <= 22 and 20 <= s <= 140 and v > 50:
                                    skin_candidates.append(pixel)
                
                if len(skin_candidates) > 100:
                    skin_candidates = np.array(skin_candidates)
                    clt_skin = MiniBatchKMeans(n_clusters=3, random_state=42)
                    clt_skin.fit(skin_candidates)
                    skin_colors = clt_skin.cluster_centers_.astype(int).tolist()
                else:
                    # Fallback to original method
                    clt = MiniBatchKMeans(n_clusters=n_colors, random_state=42)
                    clt.fit(pixels)
                    colors = clt.cluster_centers_.astype(int)
                    
                    # Separate by brightness (darker = hair, lighter = skin)
                    avg_brightness = np.mean(colors, axis=1)
                    dark_indices = np.argsort(avg_brightness)[:2]
                    light_indices = np.argsort(avg_brightness)[-3:]
                    
                    skin_colors = colors[light_indices].tolist()
                    hair_colors = colors[dark_indices].tolist()
            
            return skin_colors, hair_colors
            
        except Exception as e:
            print(f"Error extracting colors: {e}")
            return [], []
    
    def analyze_image(self, image_path):
        """
        Main analysis function for dark skin
        """
        try:
            print(f"🔍 DEBUG: Starting improved algorithm analysis for {image_path}")
            
            # Extract colors
            skin_colors, hair_colors = self.extract_dominant_colors(image_path)
            print(f"🔍 DEBUG: Extracted {len(skin_colors)} skin colors and {len(hair_colors)} hair colors")
            
            if not skin_colors or not hair_colors:
                print(f"❌ DEBUG: Could not extract skin and hair colors")
                return {
                    "error": "Could not extract colors from image",
                    "method": "improved_dark_skin"
                }
            
            # Calculate metrics
            metrics = self.calculate_dark_skin_metrics(skin_colors, hair_colors)
            print(f"🔍 DEBUG: SIVC metrics: {metrics}")
            
            # Classify season
            season, confidence, reasoning, season_percentages = self.classify_dark_skin_season(
                metrics, skin_colors, hair_colors
            )
            print(f"🔍 DEBUG: Classified as {season} with confidence {confidence}")
            
            # Get season scores for debugging
            season_scores = {
                'Spring': 0,
                'Summer': 0,
                'Autumn': 0,
                'Winter': 0
            }
            
            # Calculate season scores (reuse the logic from classify_dark_skin_season)
            intensity = metrics["intensity"]
            value = metrics["value"]
            contrast = metrics["contrast"]
            undertone = metrics["subtone"]
            
            # Spring scoring
            spring_score = 0
            if intensity > 0.35: spring_score += 2
            if value > 0.45: spring_score += 2
            if contrast > 0.12: spring_score += 2
            if undertone == "warm": spring_score += 1
            if value > 0.6: spring_score += 1
            if intensity > 0.5: spring_score += 1
            if value < 0.3: spring_score -= 2
            if intensity < 0.25: spring_score -= 2
            season_scores['Spring'] = spring_score
            
            # Summer scoring
            summer_score = 0
            if intensity < 0.25: summer_score += 2
            if 0.4 < value < 0.6: summer_score += 2
            if contrast < 0.08: summer_score += 2
            if undertone == "cool": summer_score += 1
            if intensity < 0.2: summer_score += 1
            if 0.45 < value < 0.55 and undertone == "cool" and intensity < 0.25: summer_score += 1
            season_scores['Summer'] = summer_score
            
            # Autumn scoring
            autumn_score = 0
            if intensity < 0.35: autumn_score += 2
            if value < 0.45: autumn_score += 2
            if contrast < 0.12: autumn_score += 2
            if undertone == "warm": autumn_score += 2
            if value < 0.25: autumn_score += 1
            if intensity > 0.25: autumn_score -= 1
            if 0.3 < value < 0.5 and intensity < 0.4: autumn_score += 1
            if value < 0.35 and undertone == "warm": autumn_score += 1
            season_scores['Autumn'] = autumn_score
            
            # Winter scoring
            winter_score = 0
            if intensity > 0.35: winter_score += 2
            if value < 0.45: winter_score += 2
            if contrast > 0.12: winter_score += 2
            if undertone == "cool": winter_score += 2
            if intensity > 0.5: winter_score += 2
            if value < 0.3: winter_score += 2
            if contrast > 0.2: winter_score += 2
            if intensity > 0.4 and value < 0.4 and contrast > 0.15: winter_score += 2
            if intensity > 0.45 and value < 0.35 and contrast > 0.18: winter_score += 1
            # New: Specific Winter pattern that was being misclassified as Summer
            if intensity > 0.3 and value < 0.5 and contrast > 0.1 and undertone == "cool": winter_score += 2
            season_scores['Winter'] = winter_score
            
            return {
                "season": season,
                "confidence": confidence,
                "reasoning": reasoning,
                "metrics": metrics,
                "skin_colors": skin_colors,
                "hair_colors": hair_colors,
                "method": "improved_dark_skin",
                "season_percentages": season_percentages,
                "season_scores": season_scores
            }
            
        except Exception as e:
            print(f"❌ DEBUG: Improved algorithm exception: {str(e)}")
            return {
                "error": f"Analysis failed: {str(e)}",
                "method": "improved_dark_skin"
            }

def analyze_image_with_improved_dark_skin(image_path):
    """
    Convenience function to analyze image with improved dark skin analysis
    """
    analyzer = ImprovedDarkSkinAnalyzer()
    return analyzer.analyze_image(image_path)

if __name__ == "__main__":
    # Test the improved analyzer
    test_image = "examples/autumn7.jpeg"
    if os.path.exists(test_image):
        result = analyze_image_with_improved_dark_skin(test_image)
        print("Improved Dark Skin Analysis Result:")
        print(json.dumps(result, indent=2))
    else:
        print(f"Test image {test_image} not found") 