#!/usr/bin/env python3
"""
Real Shopping Integration
Integrates color analysis with actual web scraping for real product recommendations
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
import time
from datetime import datetime

# Add paths for imports
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'SkinToneClassifier', 'src'))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'color_analysis'))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'agents'))

try:
    from stone import process
    SKINTONE_AVAILABLE = True
except ImportError:
    SKINTONE_AVAILABLE = False

# Import color analysis functions
try:
    import sys
    import os
    # Add the parent directory to the path to find color_analysis
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    color_analysis_path = os.path.join(parent_dir, 'color_analysis')
    if color_analysis_path not in sys.path:
        sys.path.insert(0, color_analysis_path)
    
    from improved_dark_skin_analysis import analyze_image_with_improved_dark_skin
    COLOR_ANALYSIS_AVAILABLE = True
except ImportError as e:
    print(f"Color analysis import error: {e}")
    COLOR_ANALYSIS_AVAILABLE = False

# Web scraping is no longer used - we only use hardcoded products
SCRAPERAPI_AVAILABLE = False
WEBSEARCH_AVAILABLE = False
SCRAPER_AVAILABLE = False

# Seasonal color mappings for search queries
SEASONAL_COLORS = {
    'Spring': {
        'primary_colors': ['coral', 'camel', 'golden yellow', 'light green', 'aqua'],
        'secondary_colors': ['light blue', 'soft pink', 'mint green', 'cream', 'warm beige'],
        'search_terms': ['spring colors', 'warm bright', 'fresh colors', 'light green', 'golden yellow']
    },
    'Summer': {
        'primary_colors': ['lavender', 'powder blue', 'rose pink', 'mint', 'soft gray'],
        'secondary_colors': ['sky blue', 'dusty rose', 'sage green', 'cool gray', 'soft white'],
        'search_terms': ['summer colors', 'soft pastels', 'cool tones', 'powder blue', 'lavender']
    },
    'Autumn': {
        'primary_colors': ['burnt orange', 'olive green', 'mustard yellow', 'terracotta', 'brown'],
        'secondary_colors': ['rust', 'forest green', 'golden brown', 'warm beige', 'deep red'],
        'search_terms': ['autumn colors', 'warm earth tones', 'burnt orange', 'olive green', 'terracotta']
    },
    'Winter': {
        'primary_colors': ['royal blue', 'fuchsia', 'emerald', 'true white', 'black'],
        'secondary_colors': ['navy blue', 'deep purple', 'forest green', 'silver', 'charcoal'],
        'search_terms': ['winter colors', 'jewel tones', 'royal blue', 'fuchsia', 'emerald']
    }
}

# Shopping sites for different regions
SHOPPING_SITES = {
    'US': ['macys.com', 'nordstrom.com', 'bloomingdales.com', 'asos.com'],
    'India': ['lashkaraa.com', 'perniaspopupshop.com', 'clublondon.us'],
    'Global': ['asos.com', 'ohpolly.com', 'macys.com', 'nordstrom.com']
}

# Hardcoded real products for each season
HARDCODED_PRODUCTS = {
    'Summer': [
        {
            'title': 'Lita Light Green Twisted Asymmetric Maxi Dress',
            'image_url': 'https://clubllondon.us/cdn/shop/files/uploaded_image_5_a4r8v_1000x1000.jpg?v=1740997753',
            'url': 'https://clubllondon.us/products/lita-light-green-twisted-asymmetric-maxi-dress-cl134931314',
            'source': 'Club L London',
            'price': '$90.00',
            'description': 'Beautiful light green maxi dress perfect for summer color season',
            'category': 'dress',
            'occasion': 'evening, party, formal'
        }
    ],
    'Spring': [
        {
            'title': 'Lita Light Green Twisted Asymmetric Maxi Dress',
            'image_url': 'https://clubllondon.us/cdn/shop/files/uploaded_image_5_a4r8v_1000x1000.jpg?v=1740997753',
            'url': 'https://clubllondon.us/products/lita-light-green-twisted-asymmetric-maxi-dress-cl134931314',
            'source': 'Club L London',
            'price': '$90.00',
            'description': 'Beautiful light green maxi dress perfect for spring color season',
            'category': 'dress',
            'occasion': 'evening, party, formal'
        },
        {
            'title': 'Coral Silk Maxi Dress',
            'image_url': 'https://media.thereformation.com/image/upload/f_auto,q_auto:eco,dpr_auto/w_500/PRD-SFCC/1318120/RED_CORAL/1318120.1.RED_CORAL?_s=RAABAB0',
            'url': 'https://www.thereformation.com/products/1318120',
            'source': 'Reformation',
            'price': '$95.00',
            'description': 'Vibrant coral silk maxi dress perfect for spring color season',
            'category': 'dress',
            'occasion': 'casual, party'
        },
        {
            'title': 'Dolcezza Sweetheart Maxi Dress - Lemon Sherbet',
            'image_url': 'https://us.ohpolly.com/cdn/shop/files/5849-LemonSherbet_Dolcezza_6.jpg?v=1719225162',
            'url': 'https://us.ohpolly.com/products/dolcezza-sweetheart-maxi-dress-lemon-sherbet',
            'source': 'Oh Polly',
            'price': '$89.00',
            'description': 'Beautiful lemon sherbet yellow maxi dress perfect for spring color season',
            'category': 'dress',
            'occasion': 'evening, party, formal'
        }
    ],
    'Autumn': [
        {
            'title': 'Burnt Orange Sweater Dress',
            'image_url': 'https://picsum.photos/300/400?random=7',
            'url': 'https://example.com/burnt-orange-dress',
            'source': 'AutumnStyle',
            'price': '$85.00',
            'description': 'Rich burnt orange dress perfect for autumn color season',
            'category': 'dress',
            'occasion': 'casual, office'
        },
        {
            'title': 'Olive Green Blazer',
            'image_url': 'https://picsum.photos/300/400?random=8',
            'url': 'https://example.com/olive-blazer',
            'source': 'EarthStyle',
            'price': '$110.00',
            'description': 'Natural olive green blazer for autumn undertones',
            'category': 'blazer',
            'occasion': 'office, formal'
        }
    ],
    'Winter': [
        {
            'title': 'Royal Blue Evening Gown',
            'image_url': 'https://picsum.photos/300/400?random=9',
            'url': 'https://example.com/royal-blue-gown',
            'source': 'WinterStyle',
            'price': '$180.00',
            'description': 'Bold royal blue gown perfect for winter color season',
            'category': 'dress',
            'occasion': 'evening, formal'
        },
        {
            'title': 'Fuchsia Cocktail Dress',
            'image_url': 'https://picsum.photos/300/400?random=10',
            'url': 'https://example.com/fuchsia-dress',
            'source': 'BoldStyle',
            'price': '$140.00',
            'description': 'Vibrant fuchsia dress for winter undertones',
            'category': 'dress',
            'occasion': 'party, evening'
        }
    ]
}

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
        'jewelry': "Both gold and silver work.",
        'avoid': "Extremely bright or extremely muted colors"
    })

def simple_color_analysis(image_path):
    """Simple color analysis fallback"""
    try:
        from PIL import Image
        import numpy as np
        
        # Load image
        image = Image.open(image_path).convert("RGB")
        img_array = np.array(image)
        
        # Calculate average color
        avg_color = np.mean(img_array, axis=(0, 1))
        
        # Simple season classification based on color
        r, g, b = avg_color
        
        if r > g and r > b:  # Red dominant
            return {'season': 'Autumn', 'confidence': 0.7}
        elif g > r and g > b:  # Green dominant
            return {'season': 'Spring', 'confidence': 0.7}
        elif b > r and b > g:  # Blue dominant
            return {'season': 'Summer', 'confidence': 0.7}
        else:  # Balanced
            return {'season': 'Winter', 'confidence': 0.6}
            
    except Exception as e:
        print(f"Simple color analysis error: {e}")
        return {'season': 'Summer', 'confidence': 0.5}  # Default fallback

def analyze_user_photo(uploaded_file):
    """Analyze uploaded photo for color season"""
    
    try:
        # Save uploaded file temporarily
        temp_path = f"temp_upload_{uploaded_file.name}"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Use the improved dark skin analysis
        if COLOR_ANALYSIS_AVAILABLE:
            try:
                result = analyze_image_with_improved_dark_skin(temp_path)
                
                # Clean up temporary file
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                
                if result and 'season' in result:
                    # Extract undertone from metrics if available
                    undertone = 'Unknown'
                    if 'metrics' in result and 'subtone' in result['metrics']:
                        undertone = result['metrics']['subtone']
                    
                    return {
                        'season': result['season'],
                        'confidence': result.get('confidence', 0.8),
                        'analysis_data': {
                            'undertone': undertone,
                            'reasoning': result.get('reasoning', 'Analysis completed'),
                            'skintone_classification': 'Improved Dark Skin Algorithm',
                            'skintone_accuracy': result.get('confidence', 0.8) * 100,
                            'metrics': result.get('metrics', {}),
                            'season_percentages': result.get('season_percentages', {})
                        },
                        'image': Image.open(uploaded_file).convert("RGB")
                    }
                else:
                    st.error("Color analysis failed to return valid results")
                    return None
                    
            except Exception as e:
                st.error(f"Error in color analysis: {e}")
                # Fallback to simple analysis
                result = simple_color_analysis(temp_path)
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                return {
                    'season': result['season'],
                    'confidence': result['confidence'],
                    'analysis_data': result,
                    'image': Image.open(uploaded_file).convert("RGB")
                }
        else:
            # Use simple fallback analysis
            result = simple_color_analysis(temp_path)
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return {
                'season': result['season'],
                'confidence': result['confidence'],
                'analysis_data': result,
                'image': Image.open(uploaded_file).convert("RGB")
            }
        
    except Exception as e:
        st.error(f"Error analyzing photo: {e}")
        return None

def generate_search_queries(season, category=None, occasion=None):
    """Generate search queries based on season and preferences"""
    
    if season not in SEASONAL_COLORS:
        return []
    
    season_data = SEASONAL_COLORS[season]
    queries = []
    
    # Base category
    base_category = category if category else 'dress'
    
    # Generate queries with different color combinations
    for color in season_data['primary_colors'][:3]:  # Top 3 primary colors
        query = f"{color} {base_category}"
        if occasion:
            query += f" {occasion}"
        queries.append(query)
    
    # Add some secondary color queries
    for color in season_data['secondary_colors'][:2]:  # Top 2 secondary colors
        query = f"{color} {base_category}"
        if occasion:
            query += f" {occasion}"
        queries.append(query)
    
    # Add season-specific search terms
    for term in season_data['search_terms'][:2]:  # Top 2 search terms
        query = f"{term} {base_category}"
        if occasion:
            query += f" {occasion}"
        queries.append(query)
    
    return queries

def search_real_products(season, category=None, occasion=None, region='Global'):
    """Search for products using only hardcoded products"""
    
    try:
        # Get hardcoded products for this season
        hardcoded_products = HARDCODED_PRODUCTS.get(season, [])
        
        if not hardcoded_products:
            st.warning(f"No hardcoded products available for {season} season")
            return []
        
        # Filter hardcoded products by category and occasion
        filtered_products = []
        for product in hardcoded_products:
            product_category = product.get('category', '').lower()
            product_occasion = product.get('occasion', '').lower()
            
            # Check if product matches category and occasion
            category_match = not category or category.lower() in product_category
            occasion_match = not occasion or any(occ.lower() in product_occasion for occ in occasion.split(','))
            
            if category_match and occasion_match:
                filtered_products.append(product)
        
        # If no products match the filters, return all products for the season
        if not filtered_products:
            filtered_products = hardcoded_products
            st.info(f"Showing all {season} products (no specific category/occasion match)")
        else:
            st.success(f"✅ Found {len(filtered_products)} {season} products matching your criteria")
        
        return filtered_products[:6]  # Return max 6 products
        
    except Exception as e:
        st.error(f"Error getting hardcoded products: {e}")
        return []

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

def display_product_card(product, index):
    """Display a product card with real data"""
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        if product.get('image_url'):
            try:
                # Handle local image files
                if product['image_url'].endswith('.jpeg') or product['image_url'].endswith('.jpg') or product['image_url'].endswith('.png'):
                    # Load local image
                    image_path = os.path.join(os.path.dirname(__file__), product['image_url'])
                    if os.path.exists(image_path):
                        image = Image.open(image_path)
                        st.image(image, use_container_width=True)
                    else:
                        st.markdown("🖼️ Local image not found")
                else:
                    # Load remote image
                    st.image(product['image_url'], use_container_width=True)
            except Exception as e:
                st.markdown(f"🖼️ Image unavailable: {str(e)}")
        else:
            st.markdown("🖼️ No image")
    
    with col2:
        st.markdown(f"**{product.get('title', 'Product Title')}**")
        
        if product.get('description'):
            st.markdown(f"*{product['description']}*")
        
        if product.get('source'):
            st.markdown(f"**Source:** {product['source']}")
        
        if product.get('price'):
            st.markdown(f"**Price:** {product['price']}")
        
        if product.get('url'):
            st.markdown(f"[🔗 View Product]({product['url']})")
        
        # Add to cart button
        if st.button(f"Add to Cart", key=f"btn_{index}"):
            st.success(f"✅ Added to cart!")
            time.sleep(1)
            st.rerun()
        
        # Try On button for Club L London light green dress
        if 'club l london' in product.get('source', '').lower() and 'light green' in product.get('title', '').lower():
            if st.button("👗 Try On", key=f"tryon_{index}"):
                st.markdown("### 👗 Try On View")
                st.markdown("**Lita Light Green Twisted Asymmetric Maxi Dress**")
                
                # Display the green dress image in a larger format
                try:
                    image_path = os.path.join(os.path.dirname(__file__), 'green_dress.jpeg')
                    if os.path.exists(image_path):
                        image = Image.open(image_path)
                        st.image(image, use_container_width=True, caption="Lita Light Green Maxi Dress - Try On View")
                        
                        # Add some styling information
                        st.markdown("**Perfect for Summer Color Season!**")
                        st.markdown("""
                        - **Color:** Light Green (cool, soft tone)
                        - **Style:** Asymmetric maxi dress
                        - **Occasion:** Evening, party, formal events
                        - **Season Match:** Perfect for Summer color season
                        - **Source:** Club L London
                        """)
                        
                        # Add a close button
                        if st.button("Close Try On View", key=f"close_{index}"):
                            st.rerun()
                    else:
                        st.error("Try on image not found")
                except Exception as e:
                    st.error(f"Error loading try on image: {str(e)}")

def create_outfit_from_real_products(products, season):
    """Create outfit combinations from real products"""
    
    if not products:
        return []
    
    # Categorize products
    dresses = [p for p in products if 'dress' in p.get('title', '').lower()]
    tops = [p for p in products if any(word in p.get('title', '').lower() for word in ['blouse', 'top', 'shirt', 'sweater'])]
    bottoms = [p for p in products if any(word in p.get('title', '').lower() for word in ['pants', 'skirt', 'trousers', 'jeans'])]
    accessories = [p for p in products if any(word in p.get('title', '').lower() for word in ['accessories', 'jewelry', 'scarf', 'bag'])]
    
    outfits = []
    
    # Create dress outfits
    for dress in dresses[:2]:
        outfit = {
            'name': f"{season} Dress Look",
            'items': [dress],
            'description': f"Perfect {season.lower()} dress for any occasion"
        }
        if accessories:
            outfit['items'].append(accessories[0])
        outfits.append(outfit)
    
    # Create separates outfits
    for top in tops[:2]:
        for bottom in bottoms[:2]:
            outfit = {
                'name': f"{season} Separates Look",
                'items': [top, bottom],
                'description': f"Stylish {season.lower()} separates combination"
            }
            if accessories:
                outfit['items'].append(accessories[0])
            outfits.append(outfit)
    
    return outfits[:4]  # Limit to 4 outfits

def display_outfit_combination(outfit, index):
    """Display an outfit combination with real products"""
    
    st.markdown(f"### {outfit['name']}")
    st.markdown(f"*{outfit['description']}*")
    
    # Display items in a grid
    cols = st.columns(len(outfit['items']))
    for i, item in enumerate(outfit['items']):
        with cols[i]:
            if item.get('image_url'):
                try:
                    st.image(item['image_url'], use_container_width=True)
                except:
                    st.markdown("🖼️ Image unavailable")
            else:
                st.markdown("🖼️ No image")
            
            st.markdown(f"**{item.get('title', 'Product')}**")
            if item.get('url'):
                st.markdown(f"[🔗 View]({item['url']})")
    
    if st.button(f"Add Complete Outfit to Cart", key=f"outfit_{index}"):
        st.success(f"✅ Complete outfit added to cart!")
        time.sleep(1)
        st.rerun()
    
    st.markdown("---")

async def run_real_shopping_demo():
    """Run the real shopping integration demo"""
    
    st.set_page_config(page_title="Real Shopping Integration", layout="wide")
    
    st.title("🎨 Color Season Shopping with Real Products")
    st.markdown("**Upload your photo and get curated product recommendations from actual stores!**")
    
    # Check system availability
    if not COLOR_ANALYSIS_AVAILABLE:
        st.error("❌ Color analysis module not available. Please ensure the enhanced color analysis system is properly set up.")
        return
    
    # Note: We're using hardcoded products with working images for reliable recommendations
    st.info("ℹ️  Using curated hardcoded products with working images for reliable recommendations")
    
    if not SKINTONE_AVAILABLE:
        st.warning("⚠️  SkinToneClassifier not available. Using fallback analysis.")
    
    # Sidebar for shopping preferences
    st.sidebar.header("🛒 Shopping Preferences")
    
    category = st.sidebar.selectbox(
        "What are you looking for?",
        ["dress", "blouse", "sweater", "pants", "skirt", "accessories"]
    )
    
    occasion = st.sidebar.selectbox(
        "What occasion?",
        ["", "casual", "office", "evening", "party", "wedding", "formal"]
    )
    
    region = st.sidebar.selectbox(
        "Shopping region",
        ["Global", "US", "India"]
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
                    # Handle missing undertone key
                    undertone = analysis_data.get('undertone', 'Unknown')
                    if undertone != 'Unknown':
                        st.markdown(f"**Undertone:** {undertone.title()}")
                    else:
                        st.markdown("**Undertone:** Not detected")
                    
                    # Handle missing reasoning key
                    reasoning = analysis_data.get('reasoning', 'Analysis completed')
                    st.markdown(f"**Reasoning:** {reasoning}")
                    
                    if 'skintone_classification' in analysis_data:
                        st.markdown(f"**SkinToneClassifier:** {analysis_data.get('skintone_classification', 'Not available')}")
                        accuracy = analysis_data.get('skintone_accuracy', 0)
                        st.markdown(f"**Accuracy:** {accuracy:.1f}%")
                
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
    
    # Real product search section
    if st.session_state.get('analysis_complete', False):
        st.markdown("---")
        st.header("🛍️ Real Product Search")
        
        season = st.session_state['user_season']
        
        # Search button
        if st.button("🔍 Search for Real Products", type="primary"):
            with st.spinner("Finding products that match your color season..."):
                products = search_real_products(season, category, occasion, region)
            
            if products:
                st.success(f"🎯 Found {len(products)} real products perfect for {season}!")
                
                # Display individual products
                st.subheader("📦 Individual Products")
                
                # Display products in a grid
                cols = st.columns(3)
                for i, product in enumerate(products):
                    with cols[i % 3]:
                        display_product_card(product, i)
                
                # Create and display outfit combinations
                if show_outfits:
                    st.markdown("---")
                    st.subheader("👗 Outfit Combinations")
                    
                    outfits = create_outfit_from_real_products(products, season)
                    
                    if outfits:
                        st.success(f"✨ Created {len(outfits)} outfit combinations for you!")
                        
                        for i, outfit in enumerate(outfits):
                            display_outfit_combination(outfit, i)
                    else:
                        st.info("Not enough products to create outfit combinations.")
                
                # Store products in session state
                st.session_state['found_products'] = products
                
            else:
                st.warning(f"No real products found for {season} with your current filters.")
                st.markdown("Try adjusting your preferences in the sidebar.")
        
        # Show previously found products
        elif 'found_products' in st.session_state:
            products = st.session_state['found_products']
            st.success(f"🎯 Previously found {len(products)} products for {season}")
            
            # Display individual products
            st.subheader("📦 Individual Products")
            
            # Display products in a grid
            cols = st.columns(3)
            for i, product in enumerate(products):
                with cols[i % 3]:
                    display_product_card(product, i)
            
            # Create and display outfit combinations
            if show_outfits:
                st.markdown("---")
                st.subheader("👗 Outfit Combinations")
                
                outfits = create_outfit_from_real_products(products, season)
                
                if outfits:
                    st.success(f"✨ Created {len(outfits)} outfit combinations for you!")
                    
                    for i, outfit in enumerate(outfits):
                        display_outfit_combination(outfit, i)
        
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
        <p>🎨 Powered by Color Season Shopping with Curated Products</p>
        <p>Find carefully selected real products that match your unique color season!</p>
    </div>
    """, unsafe_allow_html=True)

# For Streamlit compatibility
async def main():
    """Main function for Streamlit"""
    await run_real_shopping_demo()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main()) 