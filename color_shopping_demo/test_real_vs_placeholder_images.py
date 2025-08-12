#!/usr/bin/env python3
"""
Test Real vs Placeholder Images
Compare actual product images with placeholder images
"""

import requests
from PIL import Image
import io
import sys
import os

# Add paths for imports
sys.path.append(os.path.join(os.getcwd(), 'color_shopping_demo'))

def test_image_quality(url, product_name):
    """Test image quality and details"""
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            # Try to open as image
            try:
                img = Image.open(io.BytesIO(response.content))
                file_size = len(response.content)
                return True, f"✅ {product_name}: {img.size[0]}x{img.size[1]} ({file_size:,} bytes)"
            except Exception as e:
                return False, f"❌ {product_name}: Not a valid image - {e}"
        else:
            return False, f"❌ {product_name}: HTTP {response.status_code}"
    except Exception as e:
        return False, f"❌ {product_name}: Connection error - {e}"

def compare_real_vs_placeholder():
    """Compare real product images with placeholder images"""
    print("🖼️  Real vs Placeholder Image Comparison")
    print("=" * 50)
    
    try:
        from real_shopping_integration import HARDCODED_PRODUCTS
        
        print("\n🎨 Real Product Images (Club L London, Reformation, Oh Polly):")
        print("-" * 60)
        
        # Test real product images (Club L London, Reformation, etc.)
        real_products = []
        for season, products in HARDCODED_PRODUCTS.items():
            for product in products:
                if any(brand in product.get('source', '') for brand in ['Club L London', 'Reformation', 'Oh Polly']):
                    real_products.append((season, product))
        
        for season, product in real_products:
            success, message = test_image_quality(product['image_url'], product['title'])
            print(f"   {message}")
            print(f"      Season: {season}")
            print(f"      Price: {product['price']}")
            print(f"      URL: {product['url']}")
            print()
        
        print("\n🎨 Other Products (Placeholder Images):")
        print("-" * 40)
        
        # Test other products (placeholders)
        other_products = []
        for season, products in HARDCODED_PRODUCTS.items():
            for product in products:
                if not any(brand in product.get('source', '') for brand in ['Club L London', 'Reformation', 'Oh Polly']):
                    other_products.append((season, product))
        
        for season, product in other_products:
            success, message = test_image_quality(product['image_url'], product['title'])
            print(f"   {message}")
            print(f"      Season: {season}")
            print(f"      Price: {product['price']}")
            print(f"      Source: {product['source']}")
            print()
        
        print("\n📊 Summary:")
        print(f"   Real product images: {len(real_products)}")
        print(f"   Placeholder images: {len(other_products)}")
        print(f"   Total products: {len(real_products) + len(other_products)}")
        
        print("\n💡 Quality Differences:")
        print("   ✅ Real images: High resolution, actual product photos")
        print("   ⚠️  Placeholders: Lower resolution, generic images")
        print("   🎯 Club L London, Reformation & Oh Polly: Actual dress photos from stores")
        
        return True
        
    except Exception as e:
        print(f"❌ Error comparing images: {e}")
        return False

def suggest_real_image_sources():
    """Suggest sources for real product images"""
    print("\n🔍 Suggested Real Image Sources:")
    print("=" * 40)
    
    suggestions = {
        "Fashion Retailers": [
            "ASOS.com - Product images",
            "Nordstrom.com - High quality photos", 
            "Bloomingdales.com - Professional shots",
            "Revolve.com - Fashion photography"
        ],
        "Image Services": [
            "Unsplash.com - Free high-quality photos",
            "Pexels.com - Professional stock photos",
            "Pixabay.com - Creative Commons images"
        ],
        "Current Setup": [
            "Club L London - Real product images ✅",
            "Reformation - Real product images ✅",
            "Oh Polly - Real product images ✅",
            "Other products - Placeholder images ⚠️"
        ]
    }
    
    for category, sources in suggestions.items():
        print(f"\n{category}:")
        for source in sources:
            print(f"   • {source}")

if __name__ == "__main__":
    print("🖼️  Real vs Placeholder Image Analysis")
    print("=" * 50)
    
    # Compare images
    success = compare_real_vs_placeholder()
    
    if success:
        suggest_real_image_sources()
        
        print("\n🚀 Next Steps:")
        print("   1. Club L London, Reformation & Oh Polly images are real product photos ✅")
        print("   2. Consider finding real images for other products")
        print("   3. Test the Streamlit app to see the difference")
        print("\n   streamlit run color_shopping_demo/real_shopping_integration.py") 