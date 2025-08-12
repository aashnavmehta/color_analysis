#!/usr/bin/env python3
"""
Test Product Images
Check if all hardcoded product images are accessible
"""

import requests
from PIL import Image
import io
import sys
import os

# Add paths for imports
sys.path.append(os.path.join(os.getcwd(), 'color_shopping_demo'))

def test_image_url(url, product_name):
    """Test if an image URL is accessible"""
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            # Try to open as image
            try:
                img = Image.open(io.BytesIO(response.content))
                return True, f"✅ {product_name}: Image accessible ({img.size[0]}x{img.size[1]})"
            except Exception as e:
                return False, f"❌ {product_name}: URL accessible but not a valid image - {e}"
        else:
            return False, f"❌ {product_name}: HTTP {response.status_code} - {url}"
    except Exception as e:
        return False, f"❌ {product_name}: Connection error - {e}"

def test_all_product_images():
    """Test all hardcoded product images"""
    print("🖼️  Testing Hardcoded Product Images")
    print("=" * 50)
    
    try:
        from real_shopping_integration import HARDCODED_PRODUCTS
        
        total_products = 0
        working_images = 0
        
        for season, products in HARDCODED_PRODUCTS.items():
            print(f"\n🎨 {season} Season:")
            print("-" * 20)
            
            for i, product in enumerate(products, 1):
                total_products += 1
                title = product['title']
                image_url = product['image_url']
                
                print(f"\n{i}. Testing: {title}")
                success, message = test_image_url(image_url, title)
                print(f"   {message}")
                
                if success:
                    working_images += 1
        
        print(f"\n📊 Summary:")
        print(f"   Total products: {total_products}")
        print(f"   Working images: {working_images}")
        print(f"   Broken images: {total_products - working_images}")
        
        if working_images == total_products:
            print("🎉 All product images are working!")
        else:
            print("⚠️  Some product images need to be fixed")
            
        return working_images == total_products
        
    except Exception as e:
        print(f"❌ Error testing images: {e}")
        return False

def suggest_alternative_images():
    """Suggest alternative image URLs for broken ones"""
    print("\n🔧 Suggested Alternative Images")
    print("=" * 40)
    
    alternatives = {
        "Club L London Powder Blue": [
            "https://via.placeholder.com/300x400/87CEEB/FFFFFF?text=Powder+Blue+Dress",
            "https://picsum.photos/300/400?random=1",
            "https://source.unsplash.com/300x400/?dress,blue"
        ],
        "Club L London Light Green": [
            "https://via.placeholder.com/300x400/90EE90/FFFFFF?text=Light+Green+Dress",
            "https://picsum.photos/300/400?random=2",
            "https://source.unsplash.com/300x400/?dress,green"
        ]
    }
    
    for product, urls in alternatives.items():
        print(f"\n{product}:")
        for i, url in enumerate(urls, 1):
            success, message = test_image_url(url, f"Alternative {i}")
            print(f"   {i}. {message}")
            if success:
                print(f"      ✅ Recommended: {url}")
                break

if __name__ == "__main__":
    print("🖼️  Product Image Test Suite")
    print("=" * 50)
    
    # Test current images
    all_working = test_all_product_images()
    
    # If some images are broken, suggest alternatives
    if not all_working:
        suggest_alternative_images()
        
        print("\n💡 To fix broken images:")
        print("   1. Update the image_url in HARDCODED_PRODUCTS")
        print("   2. Use placeholder images for testing")
        print("   3. Find working product images from the actual stores") 