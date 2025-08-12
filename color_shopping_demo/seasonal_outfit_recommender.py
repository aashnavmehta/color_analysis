#!/usr/bin/env python3
"""
Seasonal Outfit Recommender
Integrates color analysis with shopping recommendations based on color seasons
"""

import streamlit as st
import cv2
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import io
import sys
import os
import json
import requests
from datetime import datetime

# Add paths for imports
sys.path.append(os.path.join(os.getcwd(), 'SkinToneClassifier', 'src'))
sys.path.append(os.path.join(os.getcwd(), 'color_analysis'))

try:
    from stone import process
    SKINTONE_AVAILABLE = True
except ImportError:
    SKINTONE_AVAILABLE = False

# Import color analysis functions
try:
    from enhanced_with_skintone_classifier import (
        get_dominant_colors, 
        enhanced_undertone_analysis, 
        enhanced_season_classification,
        detect_face_regions,
        analyze_with_skintone_classifier,
        get_season_details
    )
    COLOR_ANALYSIS_AVAILABLE = True
except ImportError:
    COLOR_ANALYSIS_AVAILABLE = False

# Seasonal color palettes and outfit recommendations
SEASONAL_OUTFITS = {
    'Spring': {
        'colors': ['#FFB3AB', '#FFDDA0', '#FF8882', '#A4D4AE', '#90C8F0', '#E8C3B9', '#FFF4E6', '#D9A066', '#F3A1A1', '#FFE5B4'],
        'outfits': [
            {
                'name': 'Fresh Spring Day',
                'description': 'Light and bright spring colors',
                'items': [
                    'Coral silk blouse',
                    'Camel-colored trousers',
                    'Golden yellow cardigan',
                    'Peach accessories',
                    'Light beige shoes'
                ],
                'occasion': 'Casual/Office',
                'price_range': '$50-150'
            },
            {
                'name': 'Spring Garden Party',
                'description': 'Elegant spring evening look',
                'items': [
                    'Aqua blue dress',
                    'Golden yellow heels',
                    'Peach clutch',
                    'Light coral jewelry',
                    'Soft pink lipstick'
                ],
                'occasion': 'Evening/Party',
                'price_range': '$100-300'
            },
            {
                'name': 'Spring Weekend',
                'description': 'Comfortable and stylish weekend wear',
                'items': [
                    'Light blue jeans',
                    'Coral t-shirt',
                    'Camel jacket',
                    'Golden sneakers',
                    'Peach scarf'
                ],
                'occasion': 'Weekend/Casual',
                'price_range': '$30-120'
            }
        ]
    },
    'Summer': {
        'colors': ['#C3D4E6', '#E6CCE3', '#A8B8D0', '#FFE6F0', '#AFC9C8', '#F0EBF4', '#D3BACD', '#E3E6FF', '#B3D5D1', '#E6E6FA'],
        'outfits': [
            {
                'name': 'Soft Summer Office',
                'description': 'Professional summer look',
                'items': [
                    'Lavender blouse',
                    'Powder blue skirt',
                    'Soft gray blazer',
                    'Rose pink heels',
                    'Mint accessories'
                ],
                'occasion': 'Office/Professional',
                'price_range': '$80-200'
            },
            {
                'name': 'Summer Evening',
                'description': 'Elegant summer evening',
                'items': [
                    'Sky blue dress',
                    'Rose pink heels',
                    'Lavender clutch',
                    'Soft gray jewelry',
                    'Mint green shawl'
                ],
                'occasion': 'Evening/Party',
                'price_range': '$120-350'
            },
            {
                'name': 'Summer Casual',
                'description': 'Comfortable summer day',
                'items': [
                    'Mint green top',
                    'Soft gray shorts',
                    'Lavender cardigan',
                    'Rose pink sandals',
                    'Sky blue bag'
                ],
                'occasion': 'Casual/Day',
                'price_range': '$40-100'
            }
        ]
    },
    'Autumn': {
        'colors': ['#B96C3E', '#8E5A3C', '#CDA16C', '#6B4226', '#B4A04E', '#E0B49A', '#D7C2A2', '#AC503A', '#EAC39F', '#8B4513'],
        'outfits': [
            {
                'name': 'Rich Autumn Day',
                'description': 'Warm autumn colors',
                'items': [
                    'Burnt orange sweater',
                    'Olive green pants',
                    'Mustard yellow scarf',
                    'Terracotta boots',
                    'Brown leather bag'
                ],
                'occasion': 'Casual/Office',
                'price_range': '$60-180'
            },
            {
                'name': 'Autumn Evening',
                'description': 'Elegant autumn evening',
                'items': [
                    'Rust colored dress',
                    'Olive green heels',
                    'Terracotta clutch',
                    'Mustard jewelry',
                    'Brown shawl'
                ],
                'occasion': 'Evening/Party',
                'price_range': '$100-280'
            },
            {
                'name': 'Autumn Weekend',
                'description': 'Comfortable autumn weekend',
                'items': [
                    'Mustard yellow sweater',
                    'Olive green jeans',
                    'Burnt orange jacket',
                    'Terracotta sneakers',
                    'Brown accessories'
                ],
                'occasion': 'Weekend/Casual',
                'price_range': '$50-140'
            }
        ]
    },
    'Winter': {
        'colors': ['#4169E1', '#2F4F4F', '#000000', '#B0C4DE', '#FF1493', '#DC143C', '#5F9EA0', '#8A2BE2', '#191970', '#FF4500'],
        'outfits': [
            {
                'name': 'Bold Winter Day',
                'description': 'High contrast winter look',
                'items': [
                    'True white blouse',
                    'Black pants',
                    'Royal blue blazer',
                    'Fuchsia heels',
                    'Emerald accessories'
                ],
                'occasion': 'Office/Professional',
                'price_range': '$90-250'
            },
            {
                'name': 'Winter Evening',
                'description': 'Dramatic winter evening',
                'items': [
                    'Black dress',
                    'Royal blue heels',
                    'Fuchsia clutch',
                    'Emerald jewelry',
                    'White shawl'
                ],
                'occasion': 'Evening/Party',
                'price_range': '$150-400'
            },
            {
                'name': 'Winter Casual',
                'description': 'Stylish winter casual',
                'items': [
                    'Royal blue sweater',
                    'Black jeans',
                    'White sneakers',
                    'Fuchsia scarf',
                    'Emerald bag'
                ],
                'occasion': 'Casual/Day',
                'price_range': '$70-160'
            }
        ]
    }
}

def analyze_user_photo(uploaded_file):
    """Analyze user's photo to determine color season"""
    
    if not COLOR_ANALYSIS_AVAILABLE:
        st.error("Color analysis module not available")
        return None
    
    try:
        # Save uploaded file temporarily
        temp_path = f"temp_upload_{uploaded_file.name}"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Load and process image
        image = Image.open(uploaded_file).convert("RGB")
        img_array = np.array(image)
        img = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Analyze with SkinToneClassifier
        skintone_data = None
        if SKINTONE_AVAILABLE:
            skintone_data = analyze_with_skintone_classifier(temp_path)
        
        # Detect regions and extract colors
        face_region, hair_region = detect_face_regions(img_rgb)
        skin_colors = get_dominant_colors(face_region, n_colors=6)
        hair_colors = get_dominant_colors(hair_region, n_colors=4)
        
        # Enhanced classification
        season, confidence, analysis_data = enhanced_season_classification(skin_colors, hair_colors, skintone_data)
        
        # Clean up temporary file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return {
            'season': season,
            'confidence': confidence,
            'analysis_data': analysis_data,
            'image': image
        }
        
    except Exception as e:
        st.error(f"Error analyzing photo: {e}")
        return None

def get_outfit_recommendations(season, occasion=None, budget=None):
    """Get outfit recommendations for the user's season"""
    
    if season not in SEASONAL_OUTFITS:
        return []
    
    outfits = SEASONAL_OUTFITS[season]['outfits']
    
    # Filter by occasion if specified
    if occasion and occasion != "Any":
        outfits = [outfit for outfit in outfits if occasion.lower() in outfit['occasion'].lower()]
    
    # Filter by budget if specified
    if budget:
        budget_range = budget.split('-')
        if len(budget_range) == 2:
            min_budget = int(budget_range[0].replace('$', '').replace(',', ''))
            max_budget = int(budget_range[1].replace('$', '').replace(',', ''))
            outfits = [outfit for outfit in outfits if 
                      int(outfit['price_range'].split('-')[0].replace('$', '')) <= max_budget]
    
    return outfits

def display_color_palette(colors, title):
    """Display color palette as a horizontal bar"""
    fig, ax = plt.subplots(figsize=(12, 2))
    for i, color in enumerate(colors):
        # Convert hex to RGB
        color_rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        ax.bar(i, 1, color=np.array(color_rgb)/255, width=1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=14, fontweight='bold')
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight", pad_inches=0)
    buf.seek(0)
    plt.close()
    return buf

def display_outfit_recommendation(outfit, season_colors):
    """Display an outfit recommendation"""
    
    st.markdown(f"### {outfit['name']}")
    st.markdown(f"*{outfit['description']}*")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("**Outfit Items:**")
        for item in outfit['items']:
            st.markdown(f"• {item}")
        
        st.markdown(f"**Occasion:** {outfit['occasion']}")
        st.markdown(f"**Price Range:** {outfit['price_range']}")
    
    with col2:
        # Display season colors
        palette_img = display_color_palette(season_colors, f"{outfit['name']} Colors")
        st.image(palette_img, use_container_width=True)
    
    st.markdown("---")

def run_seasonal_outfit_demo():
    """Run the main seasonal outfit recommender demo"""
    
    st.set_page_config(page_title="Seasonal Outfit Recommender", layout="wide")
    
    st.title("🎨 Seasonal Outfit Recommender")
    st.markdown("**Upload your photo and get personalized outfit recommendations based on your color season!**")
    
    # Check system availability
    if not COLOR_ANALYSIS_AVAILABLE:
        st.error("❌ Color analysis module not available. Please ensure the enhanced color analysis system is properly set up.")
        return
    
    if not SKINTONE_AVAILABLE:
        st.warning("⚠️  SkinToneClassifier not available. Using fallback analysis.")
    
    # Sidebar for user preferences
    st.sidebar.header("🎯 Preferences")
    
    occasion = st.sidebar.selectbox(
        "What occasion are you shopping for?",
        ["Any", "Casual", "Office", "Evening", "Weekend", "Party"]
    )
    
    budget = st.sidebar.selectbox(
        "What's your budget range?",
        ["Any", "$30-100", "$50-200", "$100-300", "$150-500"]
    )
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📸 Upload Your Photo")
        st.markdown("Upload a clear photo of your face in natural lighting for accurate color analysis.")
        
        uploaded_file = st.file_uploader(
            "Choose a photo...", 
            type=["jpg", "jpeg", "png"],
            help="Upload a clear photo showing your face and hair"
        )
    
    with col2:
        st.header("🎨 Your Color Season")
        
        if uploaded_file is not None:
            with st.spinner("Analyzing your color season..."):
                analysis_result = analyze_user_photo(uploaded_file)
            
            if analysis_result:
                season = analysis_result['season']
                confidence = analysis_result['confidence']
                analysis_data = analysis_result['analysis_data']
                image = analysis_result['image']
                
                # Display results
                st.success(f"✅ **Your Season: {season}**")
                st.metric("Confidence", f"{confidence:.1%}")
                
                # Display uploaded image
                st.image(image, caption="Your Photo", use_container_width=True)
                
                # Show analysis details
                with st.expander("🔬 Analysis Details"):
                    st.markdown(f"**Undertone:** {analysis_data['undertone'].title()}")
                    st.markdown(f"**Reasoning:** {analysis_data['reasoning']}")
                    if 'skintone_classification' in analysis_data:
                        st.markdown(f"**SkinToneClassifier:** {analysis_data['skintone_classification']}")
                        st.markdown(f"**Accuracy:** {analysis_data['skintone_accuracy']:.1f}%")
                
                # Get season details
                season_details = get_season_details(season)
                
                # Display color palette
                st.subheader("🎨 Your Color Palette")
                palette_img = display_color_palette(season_details['palette'], f"{season} Palette")
                st.image(palette_img, use_container_width=True)
                
                # Store session state
                st.session_state['user_season'] = season
                st.session_state['analysis_complete'] = True
                
            else:
                st.error("❌ Could not analyze your photo. Please try again with a clearer image.")
                st.session_state['analysis_complete'] = False
        else:
            st.info("👆 Upload a photo to get started!")
            st.session_state['analysis_complete'] = False
    
    # Outfit recommendations section
    if st.session_state.get('analysis_complete', False):
        st.markdown("---")
        st.header("👗 Outfit Recommendations")
        
        season = st.session_state['user_season']
        season_details = get_season_details(season)
        
        # Get recommendations
        recommendations = get_outfit_recommendations(season, occasion, budget)
        
        if recommendations:
            st.success(f"🎯 Found {len(recommendations)} outfit recommendations for {season}!")
            
            for outfit in recommendations:
                display_outfit_recommendation(outfit, season_details['palette'])
        else:
            st.warning(f"No outfit recommendations found for {season} with your current filters.")
            st.markdown("Try adjusting your preferences in the sidebar.")
        
        # Additional styling tips
        st.markdown("---")
        st.header("💡 Styling Tips for Your Season")
        
        col3, col4, col5 = st.columns(3)
        
        with col3:
            st.markdown("#### 💄 Makeup")
            st.write(season_details['makeup'])
        
        with col4:
            st.markdown("#### 💍 Jewelry")
            st.write(season_details['jewelry'])
        
        with col5:
            st.markdown("#### 👗 Style Tips")
            st.write(season_details['style_tips'])
        
        # Colors to avoid
        st.markdown("#### ❌ Colors to Avoid")
        st.write(season_details['avoid'])
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🎨 Powered by Enhanced Color Analysis with SkinToneClassifier</p>
        <p>Upload a clear photo in natural lighting for best results!</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    run_seasonal_outfit_demo() 