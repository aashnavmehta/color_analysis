#!/usr/bin/env python3
"""
Test script for the real shopping integration
"""

import sys
import os
import asyncio

# Add paths for imports
sys.path.append(os.path.join(os.getcwd(), 'SkinToneClassifier', 'src'))
sys.path.append(os.path.join(os.getcwd(), 'color_analysis'))
sys.path.append(os.path.join(os.getcwd(), 'agents'))
sys.path.append(os.getcwd())  # Add root directory for web_search.py

def test_imports():
    """Test that all required imports work"""
    
    print("🧪 Testing Real Shopping Integration Imports")
    print("=" * 55)
    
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
    
    # Test web scraper
    try:
        from simple_scraperapi_agent import SimpleScraperAPIAgent
        from web_search import SearchAgent
        print("✅ Web scraper functions imported successfully")
        SCRAPER_AVAILABLE = True
    except ImportError as e:
        print(f"❌ Web scraper import failed: {e}")
        SCRAPER_AVAILABLE = False
    
    # Test real shopping integration
    try:
        from real_shopping_integration import (
            analyze_user_photo,
            generate_search_queries,
            search_real_products,
            display_product_card,
            create_outfit_from_real_products
        )
        print("✅ Real shopping integration functions imported successfully")
        REAL_SHOPPING_AVAILABLE = True
    except ImportError as e:
        print(f"❌ Real shopping integration import failed: {e}")
        REAL_SHOPPING_AVAILABLE = False
    
    return {
        'skintone': SKINTONE_AVAILABLE,
        'color_analysis': COLOR_ANALYSIS_AVAILABLE,
        'scraper': SCRAPER_AVAILABLE,
        'real_shopping': REAL_SHOPPING_AVAILABLE
    }

def test_seasonal_colors():
    """Test seasonal color mappings"""
    
    print("\n🎨 Testing Seasonal Color Mappings")
    print("=" * 35)
    
    try:
        from real_shopping_integration import SEASONAL_COLORS
        
        seasons = ['Spring', 'Summer', 'Autumn', 'Winter']
        
        for season in seasons:
            if season in SEASONAL_COLORS:
                colors = SEASONAL_COLORS[season]
                primary = len(colors['primary_colors'])
                secondary = len(colors['secondary_colors'])
                search_terms = len(colors['search_terms'])
                print(f"✅ {season}: {primary} primary, {secondary} secondary, {search_terms} search terms")
            else:
                print(f"❌ {season}: Missing data")
        
        return True
    except ImportError as e:
        print(f"❌ Could not import seasonal colors: {e}")
        return False

def test_search_queries():
    """Test search query generation"""
    
    print("\n🔍 Testing Search Query Generation")
    print("=" * 35)
    
    try:
        from real_shopping_integration import generate_search_queries
        
        test_cases = [
            ('Spring', 'dress', 'casual'),
            ('Summer', 'blouse', 'office'),
            ('Autumn', 'sweater', ''),
            ('Winter', 'dress', 'party')
        ]
        
        for season, category, occasion in test_cases:
            queries = generate_search_queries(season, category, occasion)
            print(f"✅ {season} {category} {occasion}: {len(queries)} queries")
            for query in queries[:2]:  # Show first 2 queries
                print(f"   - {query}")
        
        return True
    except ImportError as e:
        print(f"❌ Could not test search queries: {e}")
        return False

def test_shopping_sites():
    """Test shopping sites configuration"""
    
    print("\n🛍️ Testing Shopping Sites Configuration")
    print("=" * 40)
    
    try:
        from real_shopping_integration import SHOPPING_SITES
        
        regions = ['US', 'India', 'Global']
        
        for region in regions:
            if region in SHOPPING_SITES:
                sites = SHOPPING_SITES[region]
                print(f"✅ {region}: {len(sites)} shopping sites")
                for site in sites[:2]:  # Show first 2 sites
                    print(f"   - {site}")
            else:
                print(f"❌ {region}: Missing data")
        
        return True
    except ImportError as e:
        print(f"❌ Could not test shopping sites: {e}")
        return False

async def test_scraper_availability():
    """Test if scraper is available and working"""
    
    print("\n🔧 Testing Scraper Availability")
    print("=" * 30)
    
    try:
        from simple_scraperapi_agent import SimpleScraperAPIAgent
        from web_search import SearchAgent
        
        # Test ScraperAPI agent
        try:
            scraper = SimpleScraperAPIAgent()
            print("✅ ScraperAPI agent initialized successfully")
            SCRAPERAPI_OK = True
        except Exception as e:
            print(f"❌ ScraperAPI agent failed: {e}")
            SCRAPERAPI_OK = False
        
        # Test Search agent
        try:
            search_agent = SearchAgent()
            print("✅ Search agent initialized successfully")
            SEARCH_OK = True
        except Exception as e:
            print(f"❌ Search agent failed: {e}")
            SEARCH_OK = False
        
        return SCRAPERAPI_OK and SEARCH_OK
        
    except ImportError as e:
        print(f"❌ Could not test scraper: {e}")
        return False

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

async def main():
    """Main test function"""
    
    print("🛍️ Real Shopping Integration Test Suite")
    print("=" * 50)
    
    # Test imports
    import_results = test_imports()
    
    # Test seasonal colors
    colors_available = test_seasonal_colors()
    
    # Test search queries
    queries_available = test_search_queries()
    
    # Test shopping sites
    sites_available = test_shopping_sites()
    
    # Test scraper availability
    scraper_available = await test_scraper_availability()
    
    # Test color analysis
    analysis_results = test_color_analysis()
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 20)
    
    all_imports_ok = all(import_results.values())
    all_examples_ok = all(analysis_results.values()) if analysis_results else False
    
    print(f"Imports: {'✅ All OK' if all_imports_ok else '❌ Some failed'}")
    print(f"Colors: {'✅ Available' if colors_available else '❌ Missing'}")
    print(f"Queries: {'✅ Available' if queries_available else '❌ Missing'}")
    print(f"Sites: {'✅ Available' if sites_available else '❌ Missing'}")
    print(f"Scraper: {'✅ Available' if scraper_available else '❌ Missing'}")
    print(f"Examples: {'✅ All OK' if all_examples_ok else '❌ Some missing'}")
    
    if all_imports_ok and colors_available and queries_available and sites_available and scraper_available and all_examples_ok:
        print("\n🎉 All tests passed! Real shopping integration is ready to run.")
        print("\n🚀 To run the real shopping demo:")
        print("  streamlit run color_shopping_demo/real_shopping_integration.py")
    else:
        print("\n⚠️  Some tests failed. Please check the issues above.")
    
    return all_imports_ok and colors_available and queries_available and sites_available and scraper_available and all_examples_ok

if __name__ == "__main__":
    asyncio.run(main()) 