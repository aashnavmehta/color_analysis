#!/usr/bin/env python3
"""
Test Streamlit Image Display
Verify that product images display correctly in the Streamlit app
"""

import streamlit as st
import sys
import os

# Add paths for imports
sys.path.append(os.path.join(os.getcwd(), 'color_shopping_demo'))

def test_streamlit_image_display():
    """Test if images can be displayed in Streamlit"""
    print("🖼️  Testing Streamlit Image Display")
    print("=" * 40)
    
    try:
        from real_shopping_integration import HARDCODED_PRODUCTS, display_product_card
        
        print("✅ Successfully imported display functions")
        
        # Test a few products from each season
        test_products = []
        for season, products in HARDCODED_PRODUCTS.items():
            if products:
                test_products.append((season, products[0]))
        
        print(f"\n📦 Testing {len(test_products)} sample products:")
        
        for season, product in test_products:
            print(f"\n🎨 {season}: {product['title']}")
            print(f"   Image URL: {product['image_url']}")
            print(f"   Price: {product['price']}")
            print(f"   Source: {product['source']}")
            
            # Test if the image URL is valid
            try:
                import requests
                response = requests.get(product['image_url'], timeout=5)
                if response.status_code == 200:
                    print(f"   ✅ Image accessible ({len(response.content)} bytes)")
                else:
                    print(f"   ❌ Image not accessible (HTTP {response.status_code})")
            except Exception as e:
                print(f"   ❌ Image test failed: {e}")
        
        print("\n🎉 Streamlit image display test completed!")
        print("\n💡 To test the full Streamlit app:")
        print("   streamlit run color_shopping_demo/real_shopping_integration.py")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing Streamlit images: {e}")
        return False

if __name__ == "__main__":
    test_streamlit_image_display() 