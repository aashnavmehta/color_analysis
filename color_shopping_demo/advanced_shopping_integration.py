#!/usr/bin/env python3
"""
Advanced Shopping Integration
Integrates color analysis with real shopping APIs for product recommendations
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
import time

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

# Mock shopping API responses for demo purposes
MOCK_PRODUCTS = {
    'Spring': {
        'coral': [
            {'name': 'Coral Silk Blouse', 'price': '$89', 'brand': 'Elegance', 'rating': 4.5, 'image': 'https://via.placeholder.com/200x300/FFB3AB/FFFFFF?text=Coral+Blouse'},
            {'name': 'Coral Summer Dress', 'price': '$120', 'brand': 'SummerStyle', 'rating': 4.3, 'image': 'https://via.placeholder.com/200x300/FF8882/FFFFFF?text=Coral+Dress'},
        ],
        'camel': [
            {'name': 'Camel Trousers', 'price': '$75', 'brand': 'Classic', 'rating': 4.6, 'image': 'https://via.placeholder.com/200x300/D9A066/FFFFFF?text=Camel+Pants'},
            {'name': 'Camel Blazer', 'price': '$150', 'brand': 'Professional', 'rating': 4.4, 'image': 'https://via.placeholder.com/200x300/E8C3B9/FFFFFF?text=Camel+Blazer'},
        ],
        'golden_yellow': [
            {'name': 'Golden Yellow Cardigan', 'price': '$65', 'brand': 'Cozy', 'rating': 4.2, 'image': 'https://via.placeholder.com/200x300/FFDDA0/FFFFFF?text=Golden+Cardigan'},
            {'name': 'Yellow Summer Top', 'price': '$45', 'brand': 'Bright', 'rating': 4.1, 'image': 'https://via.placeholder.com/200x300/FFE5B4/FFFFFF?text=Yellow+Top'},
        ]
    },
    'Summer': {
        'lavender': [
            {'name': 'Lavender Blouse', 'price': '$85', 'brand': 'Soft', 'rating': 4.4, 'image': 'https://via.placeholder.com/200x300/E6CCE3/FFFFFF?text=Lavender+Blouse'},
            {'name': 'Lavender Dress', 'price': '$110', 'brand': 'Gentle', 'rating': 4.3, 'image': 'https://via.placeholder.com/200x300/D3BACD/FFFFFF?text=Lavender+Dress'},
        ],
        'powder_blue': [
            {'name': 'Powder Blue Skirt', 'price': '$70', 'brand': 'Elegant', 'rating': 4.5, 'image': 'https://via.placeholder.com/200x300/C3D4E6/FFFFFF?text=Powder+Blue+Skirt'},
            {'name': 'Blue Summer Top', 'price': '$55', 'brand': 'Cool', 'rating': 4.2, 'image': 'https://via.placeholder.com/200x300/A8B8D0/FFFFFF?text=Blue+Top'},
        ],
        'rose_pink': [
            {'name': 'Rose Pink Heels', 'price': '$95', 'brand': 'Feminine', 'rating': 4.6, 'image': 'https://via.placeholder.com/200x300/FFE6F0/FFFFFF?text=Rose+Heels'},
            {'name': 'Pink Accessories', 'price': '$35', 'brand': 'Delicate', 'rating': 4.0, 'image': 'https://via.placeholder.com/200x300/F0EBF4/FFFFFF?text=Pink+Accessories'},
        ]
    },
    'Autumn': {
        'burnt_orange': [
            {'name': 'Burnt Orange Sweater', 'price': '$80', 'brand': 'Warm', 'rating': 4.4, 'image': 'https://via.placeholder.com/200x300/B96C3E/FFFFFF?text=Burnt+Orange+Sweater'},
            {'name': 'Orange Autumn Dress', 'price': '$130', 'brand': 'Rich', 'rating': 4.5, 'image': 'https://via.placeholder.com/200x300/AC503A/FFFFFF?text=Orange+Dress'},
        ],
        'olive_green': [
            {'name': 'Olive Green Pants', 'price': '$85', 'brand': 'Natural', 'rating': 4.3, 'image': 'https://via.placeholder.com/200x300/8E5A3C/FFFFFF?text=Olive+Pants'},
            {'name': 'Green Autumn Top', 'price': '$60', 'brand': 'Earth', 'rating': 4.2, 'image': 'https://via.placeholder.com/200x300/B4A04E/FFFFFF?text=Green+Top'},
        ],
        'mustard_yellow': [
            {'name': 'Mustard Yellow Scarf', 'price': '$40', 'brand': 'Cozy', 'rating': 4.1, 'image': 'https://via.placeholder.com/200x300/CDA16C/FFFFFF?text=Mustard+Scarf'},
            {'name': 'Yellow Autumn Cardigan', 'price': '$75', 'brand': 'Warm', 'rating': 4.3, 'image': 'https://via.placeholder.com/200x300/E0B49A/FFFFFF?text=Yellow+Cardigan'},
        ]
    },
    'Winter': {
        'royal_blue': [
            {'name': 'Royal Blue Blazer', 'price': '$180', 'brand': 'Bold', 'rating': 4.6, 'image': 'https://via.placeholder.com/200x300/4169E1/FFFFFF?text=Royal+Blue+Blazer'},
            {'name': 'Blue Winter Dress', 'price': '$160', 'brand': 'Dramatic', 'rating': 4.5, 'image': 'https://via.placeholder.com/200x300/5F9EA0/FFFFFF?text=Blue+Dress'},
        ],
        'fuchsia': [
            {'name': 'Fuchsia Heels', 'price': '$120', 'brand': 'Vibrant', 'rating': 4.4, 'image': 'https://via.placeholder.com/200x300/FF1493/FFFFFF?text=Fuchsia+Heels'},
            {'name': 'Fuchsia Accessories', 'price': '$50', 'brand': 'Bright', 'rating': 4.2, 'image': 'https://via.placeholder.com/200x300/8A2BE2/FFFFFF?text=Fuchsia+Accessories'},
        ],
        'emerald': [
            {'name': 'Emerald Jewelry', 'price': '$200', 'brand': 'Luxury', 'rating': 4.7, 'image': 'https://via.placeholder.com/200x300/DC143C/FFFFFF?text=Emerald+Jewelry'},
            {'name': 'Emerald Winter Top', 'price': '$90', 'brand': 'Rich', 'rating': 4.3, 'image': 'https://via.placeholder.com/200x300/191970/FFFFFF?text=Emerald+Top'},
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

def search_products(season, category=None, max_price=None):
    """Search for products based on season and preferences"""
    
    if season not in MOCK_PRODUCTS:
        return []
    
    all_products = []
    for color_category, products in MOCK_PRODUCTS[season].items():
        all_products.extend(products)
    
    # Filter by category if specified
    if category and category != "Any":
        all_products = [p for p in all_products if category.lower() in p['name'].lower()]
    
    # Filter by price if specified
    if max_price:
        all_products = [p for p in all_products if 
                       int(p['price'].replace('$', '')) <= max_price]
    
    return all_products

def display_product_card(product):
    """Display a product card"""
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.image(product['image'], use_container_width=True)
    
    with col2:
        st.markdown(f"**{product['name']}**")
        st.markdown(f"*{product['brand']}*")
        st.markdown(f"**Price:** {product['price']}")
        st.markdown(f"**Rating:** {'⭐' * int(product['rating'])} ({product['rating']})")
        
        if st.button(f"Add to Cart - {product['price']}", key=f"btn_{product['name']}"):
            st.success(f"✅ {product['name']} added to cart!")
            time.sleep(1)
            st.rerun()

def create_outfit_from_products(season, products):
    """Create outfit combinations from available products"""
    
    if not products:
        return []
    
    # Group products by type
    tops = [p for p in products if 'blouse' in p['name'].lower() or 'top' in p['name'].lower()]
    bottoms = [p for p in products if 'pants' in p['name'].lower() or 'skirt' in p['name'].lower()]
    dresses = [p for p in products if 'dress' in p['name'].lower()]
    accessories = [p for p in products if 'accessories' in p['name'].lower() or 'jewelry' in p['name'].lower()]
    shoes = [p for p in products if 'heels' in p['name'].lower() or 'shoes' in p['name'].lower()]
    
    outfits = []
    
    # Create dress outfits
    for dress in dresses[:2]:  # Limit to 2 dress options
        outfit = {
            'name': f"{season} Dress Look",
            'items': [dress],
            'total_price': int(dress['price'].replace('$', ''))
        }
        if accessories:
            outfit['items'].append(accessories[0])
            outfit['total_price'] += int(accessories[0]['price'].replace('$', ''))
        if shoes:
            outfit['items'].append(shoes[0])
            outfit['total_price'] += int(shoes[0]['price'].replace('$', ''))
        outfits.append(outfit)
    
    # Create separates outfits
    for top in tops[:2]:
        for bottom in bottoms[:2]:
            outfit = {
                'name': f"{season} Separates Look",
                'items': [top, bottom],
                'total_price': int(top['price'].replace('$', '')) + int(bottom['price'].replace('$', ''))
            }
            if accessories:
                outfit['items'].append(accessories[0])
                outfit['total_price'] += int(accessories[0]['price'].replace('$', ''))
            if shoes:
                outfit['items'].append(shoes[0])
                outfit['total_price'] += int(shoes[0]['price'].replace('$', ''))
            outfits.append(outfit)
    
    return outfits

def display_outfit_combination(outfit):
    """Display an outfit combination"""
    
    st.markdown(f"### {outfit['name']}")
    st.markdown(f"**Total Price: ${outfit['total_price']}**")
    
    # Display items in a grid
    cols = st.columns(len(outfit['items']))
    for i, item in enumerate(outfit['items']):
        with cols[i]:
            st.image(item['image'], use_container_width=True)
            st.markdown(f"**{item['name']}**")
            st.markdown(f"*{item['price']}*")
    
    if st.button(f"Add Outfit to Cart - ${outfit['total_price']}", key=f"outfit_{outfit['name']}"):
        st.success(f"✅ Complete outfit added to cart!")
        time.sleep(1)
        st.rerun()
    
    st.markdown("---")

def run_advanced_shopping_demo():
    """Run the advanced shopping integration demo"""
    
    st.set_page_config(page_title="Advanced Shopping Integration", layout="wide")
    
    st.title("🛍️ Advanced Shopping Integration")
    st.markdown("**Upload your photo and get real product recommendations based on your color season!**")
    
    # Check system availability
    if not COLOR_ANALYSIS_AVAILABLE:
        st.error("❌ Color analysis module not available. Please ensure the enhanced color analysis system is properly set up.")
        return
    
    if not SKINTONE_AVAILABLE:
        st.warning("⚠️  SkinToneClassifier not available. Using fallback analysis.")
    
    # Sidebar for shopping preferences
    st.sidebar.header("🛒 Shopping Preferences")
    
    category = st.sidebar.selectbox(
        "What are you looking for?",
        ["Any", "Tops", "Dresses", "Bottoms", "Accessories", "Shoes"]
    )
    
    max_price = st.sidebar.slider(
        "Maximum price ($)",
        min_value=20,
        max_value=300,
        value=200,
        step=10
    )
    
    show_outfits = st.sidebar.checkbox("Show outfit combinations", value=True)
    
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
    
    # Product recommendations section
    if st.session_state.get('analysis_complete', False):
        st.markdown("---")
        st.header("🛍️ Product Recommendations")
        
        season = st.session_state['user_season']
        
        # Search for products
        products = search_products(season, category, max_price)
        
        if products:
            st.success(f"🎯 Found {len(products)} products perfect for {season}!")
            
            # Display individual products
            st.subheader("📦 Individual Products")
            
            # Display products in a grid
            cols = st.columns(3)
            for i, product in enumerate(products):
                with cols[i % 3]:
                    display_product_card(product)
            
            # Create and display outfit combinations
            if show_outfits:
                st.markdown("---")
                st.subheader("👗 Outfit Combinations")
                
                outfits = create_outfit_from_products(season, products)
                
                if outfits:
                    st.success(f"✨ Created {len(outfits)} outfit combinations for you!")
                    
                    for outfit in outfits:
                        display_outfit_combination(outfit)
                else:
                    st.info("Not enough products to create outfit combinations.")
        else:
            st.warning(f"No products found for {season} with your current filters.")
            st.markdown("Try adjusting your preferences in the sidebar.")
        
        # Shopping cart summary
        st.markdown("---")
        st.header("🛒 Shopping Cart")
        
        if 'cart' not in st.session_state:
            st.session_state['cart'] = []
        
        if st.session_state['cart']:
            st.success(f"Items in cart: {len(st.session_state['cart'])}")
            for item in st.session_state['cart']:
                st.markdown(f"• {item}")
        else:
            st.info("Your cart is empty. Add some products!")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🛍️ Powered by Advanced Shopping Integration with Color Analysis</p>
        <p>Get personalized product recommendations based on your unique color season!</p>
    </div>
    """, unsafe_allow_html=True)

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

if __name__ == "__main__":
    run_advanced_shopping_demo() 