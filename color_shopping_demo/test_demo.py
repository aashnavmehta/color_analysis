#!/usr/bin/env python3
"""
Test script for the color shopping demo
"""

import sys
import os

# Add paths for imports
sys.path.append(os.path.join(os.getcwd(), 'SkinToneClassifier', 'src'))
sys.path.append(os.path.join(os.getcwd(), 'color_analysis'))

def test_imports():
    """Test that all required imports work"""
    
    print("🧪 Testing Color Shopping Demo Imports")
    print("=" * 50)
    
    # Test SkinToneClassifier
    try:
        from stone import process
        print("✅ SkinToneClassifier imported successfully")
        SKINTONE_AVAILABLE = True
    except ImportError as e:
        print(f"❌ SkinToneClassifier import failed: {e}")
        SKINTONE_AVAILABLE = False
    
    # Test color analysis functions
    try:
        from enhanced_with_skintone_classifier import (
            get_dominant_colors, 
            enhanced_undertone_analysis, 
            enhanced_season_classification,
            detect_face_regions,
            analyze_with_skintone_classifier,
            get_season_details
        )
        print("✅ Color analysis functions imported successfully")
        COLOR_ANALYSIS_AVAILABLE = True
    except ImportError as e:
        print(f"❌ Color analysis import failed: {e}")
        COLOR_ANALYSIS_AVAILABLE = False
    
    # Test demo functions
    try:
        from seasonal_outfit_recommender import (
            analyze_user_photo,
            get_outfit_recommendations,
            display_color_palette,
            display_outfit_recommendation
        )
        print("✅ Basic demo functions imported successfully")
        BASIC_DEMO_AVAILABLE = True
    except ImportError as e:
        print(f"❌ Basic demo import failed: {e}")
        BASIC_DEMO_AVAILABLE = False
    
    try:
        from advanced_shopping_integration import (
            search_products,
            display_product_card,
            create_outfit_from_products,
            display_outfit_combination
        )
        print("✅ Advanced demo functions imported successfully")
        ADVANCED_DEMO_AVAILABLE = True
    except ImportError as e:
        print(f"❌ Advanced demo import failed: {e}")
        ADVANCED_DEMO_AVAILABLE = False
    
    return {
        'skintone': SKINTONE_AVAILABLE,
        'color_analysis': COLOR_ANALYSIS_AVAILABLE,
        'basic_demo': BASIC_DEMO_AVAILABLE,
        'advanced_demo': ADVANCED_DEMO_AVAILABLE
    }

def test_color_analysis():
    """Test color analysis with example images"""
    
    print("\n🔬 Testing Color Analysis")
    print("=" * 30)
    
    if not os.path.exists("color_analysis/examples"):
        print("❌ Examples directory not found")
        return False
    
    examples = [
        'spring_test.JPG',
        'summer_test.png', 
        'autumn_test.jpeg',
        'winter_test.png'
    ]
    
    results = {}
    
    for example in examples:
        filepath = f"color_analysis/examples/{example}"
        if os.path.exists(filepath):
            print(f"✅ Found {example}")
            results[example] = True
        else:
            print(f"❌ Missing {example}")
            results[example] = False
    
    return results

def test_seasonal_outfits():
    """Test seasonal outfit data"""
    
    print("\n👗 Testing Seasonal Outfits Data")
    print("=" * 35)
    
    try:
        from seasonal_outfit_recommender import SEASONAL_OUTFITS
        
        seasons = ['Spring', 'Summer', 'Autumn', 'Winter']
        
        for season in seasons:
            if season in SEASONAL_OUTFITS:
                outfits = SEASONAL_OUTFITS[season]['outfits']
                colors = SEASONAL_OUTFITS[season]['colors']
                print(f"✅ {season}: {len(outfits)} outfits, {len(colors)} colors")
            else:
                print(f"❌ {season}: Missing data")
        
        return True
    except ImportError as e:
        print(f"❌ Could not import seasonal outfits: {e}")
        return False

def test_mock_products():
    """Test mock product data"""
    
    print("\n🛍️ Testing Mock Products Data")
    print("=" * 30)
    
    try:
        from advanced_shopping_integration import MOCK_PRODUCTS
        
        seasons = ['Spring', 'Summer', 'Autumn', 'Winter']
        
        for season in seasons:
            if season in MOCK_PRODUCTS:
                color_categories = MOCK_PRODUCTS[season]
                total_products = sum(len(products) for products in color_categories.values())
                print(f"✅ {season}: {len(color_categories)} color categories, {total_products} products")
            else:
                print(f"❌ {season}: Missing data")
        
        return True
    except ImportError as e:
        print(f"❌ Could not import mock products: {e}")
        return False

def main():
    """Main test function"""
    
    print("🎨 Color Shopping Demo Test Suite")
    print("=" * 50)
    
    # Test imports
    import_results = test_imports()
    
    # Test color analysis
    analysis_results = test_color_analysis()
    
    # Test seasonal outfits
    outfits_available = test_seasonal_outfits()
    
    # Test mock products
    products_available = test_mock_products()
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 20)
    
    all_imports_ok = all(import_results.values())
    all_examples_ok = all(analysis_results.values()) if analysis_results else False
    
    print(f"Imports: {'✅ All OK' if all_imports_ok else '❌ Some failed'}")
    print(f"Examples: {'✅ All OK' if all_examples_ok else '❌ Some missing'}")
    print(f"Outfits: {'✅ Available' if outfits_available else '❌ Missing'}")
    print(f"Products: {'✅ Available' if products_available else '❌ Missing'}")
    
    if all_imports_ok and all_examples_ok and outfits_available and products_available:
        print("\n🎉 All tests passed! Demo is ready to run.")
        print("\n🚀 To run the demos:")
        print("  Basic demo: streamlit run color_shopping_demo/seasonal_outfit_recommender.py")
        print("  Advanced demo: streamlit run color_shopping_demo/advanced_shopping_integration.py")
    else:
        print("\n⚠️  Some tests failed. Please check the issues above.")
    
    return all_imports_ok and all_examples_ok and outfits_available and products_available

if __name__ == "__main__":
    main() 