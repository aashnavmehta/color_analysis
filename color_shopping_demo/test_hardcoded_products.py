#!/usr/bin/env python3
"""
Test script for hardcoded products integration
"""

import sys
import os

# Add paths for imports
sys.path.append(os.path.join(os.getcwd(), 'SkinToneClassifier', 'src'))
sys.path.append(os.path.join(os.getcwd(), 'color_analysis'))
sys.path.append(os.path.join(os.getcwd(), 'agents'))
sys.path.append(os.getcwd())

def test_hardcoded_products():
    """Test hardcoded products data"""
    
    print("🛍️ Testing Hardcoded Products Integration")
    print("=" * 50)
    
    try:
        from real_shopping_integration import HARDCODED_PRODUCTS
        
        seasons = ['Spring', 'Summer', 'Autumn', 'Winter']
        
        for season in seasons:
            if season in HARDCODED_PRODUCTS:
                products = HARDCODED_PRODUCTS[season]
                print(f"✅ {season}: {len(products)} hardcoded products")
                
                for i, product in enumerate(products):
                    print(f"   {i+1}. {product['title']}")
                    print(f"      Price: {product['price']}")
                    print(f"      Source: {product['source']}")
                    print(f"      Category: {product['category']}")
                    print(f"      URL: {product['url']}")
                    print()
            else:
                print(f"❌ {season}: No hardcoded products")
        
        return True
    except ImportError as e:
        print(f"❌ Could not import hardcoded products: {e}")
        return False

def test_club_london_dresses():
    """Test the specific Club L London dresses"""
    
    print("\n👗 Testing Club L London Dresses")
    print("=" * 40)
    
    try:
        from real_shopping_integration import HARDCODED_PRODUCTS
        
        # Find all Club L London dresses
        club_dresses = []
        for season, products in HARDCODED_PRODUCTS.items():
            for product in products:
                if 'Club L London' in product.get('source', ''):
                    club_dresses.append((season, product))
        
        if club_dresses:
            print(f"✅ Found {len(club_dresses)} Club L London dresses!")
            
            for season, dress in club_dresses:
                print(f"\n   **{season} Season:**")
                print(f"   Title: {dress['title']}")
                print(f"   Price: {dress['price']}")
                print(f"   URL: {dress['url']}")
                print(f"   Description: {dress['description']}")
                print(f"   Category: {dress['category']}")
                print(f"   Occasion: {dress['occasion']}")
                
                # Verify color matches season
                if season == 'Summer' and 'powder blue' in dress['title'].lower():
                    print("   ✅ Perfect! Powder blue color matches Summer season")
                elif season == 'Spring' and 'light green' in dress['title'].lower():
                    print("   ✅ Perfect! Light green color matches Spring season")
                else:
                    print(f"   ⚠️  Color may not match {season} season")
            
            return True
        else:
            print("❌ Club L London dresses not found")
            return False
            
    except Exception as e:
        print(f"❌ Error testing Club L London dresses: {e}")
        return False

def test_product_filtering():
    """Test product filtering by category and occasion"""
    
    print("\n🔍 Testing Product Filtering")
    print("=" * 30)
    
    try:
        from real_shopping_integration import HARDCODED_PRODUCTS
        
        # Test filtering by category
        summer_products = HARDCODED_PRODUCTS.get('Summer', [])
        dresses = [p for p in summer_products if p.get('category') == 'dress']
        blouses = [p for p in summer_products if p.get('category') == 'blouse']
        
        print(f"✅ Summer dresses: {len(dresses)}")
        print(f"✅ Summer blouses: {len(blouses)}")
        
        # Test filtering by occasion
        evening_products = [p for p in summer_products if 'evening' in p.get('occasion', '')]
        office_products = [p for p in summer_products if 'office' in p.get('occasion', '')]
        
        print(f"✅ Evening products: {len(evening_products)}")
        print(f"✅ Office products: {len(office_products)}")
        
        return True
    except Exception as e:
        print(f"❌ Error testing product filtering: {e}")
        return False

def test_search_query_generation():
    """Test search query generation with hardcoded products"""
    
    print("\n🔍 Testing Search Query Generation")
    print("=" * 40)
    
    try:
        from real_shopping_integration import generate_search_queries
        
        test_cases = [
            ('Summer', 'dress', 'evening'),
            ('Spring', 'sweater', ''),
            ('Autumn', 'dress', 'office'),
            ('Winter', 'dress', 'party')
        ]
        
        for season, category, occasion in test_cases:
            queries = generate_search_queries(season, category, occasion)
            print(f"✅ {season} {category} {occasion}: {len(queries)} queries")
            for query in queries[:2]:
                print(f"   - {query}")
            print()
        
        return True
    except Exception as e:
        print(f"❌ Error testing search queries: {e}")
        return False

def main():
    """Main test function"""
    
    print("🛍️ Hardcoded Products Integration Test Suite")
    print("=" * 55)
    
    # Test hardcoded products
    products_ok = test_hardcoded_products()
    
    # Test Club L London dresses
    club_dress_ok = test_club_london_dresses()
    
    # Test product filtering
    filtering_ok = test_product_filtering()
    
    # Test search queries
    queries_ok = test_search_query_generation()
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 20)
    
    print(f"Hardcoded Products: {'✅ Available' if products_ok else '❌ Missing'}")
    print(f"Club L London Dresses: {'✅ Found' if club_dress_ok else '❌ Missing'}")
    print(f"Product Filtering: {'✅ Working' if filtering_ok else '❌ Failed'}")
    print(f"Search Queries: {'✅ Working' if queries_ok else '❌ Failed'}")
    
    if products_ok and club_dress_ok and filtering_ok and queries_ok:
        print("\n🎉 All tests passed! Hardcoded products integration is ready.")
        print("\n🚀 Club L London dresses will now appear for matching color seasons!")
        print("   - Powder blue dress for Summer users")
        print("   - Light green dress for Spring users")
        print("\nTo test the integration:")
        print("  streamlit run color_shopping_demo/real_shopping_integration.py")
    else:
        print("\n⚠️  Some tests failed. Please check the issues above.")
    
    return products_ok and club_dress_ok and filtering_ok and queries_ok

if __name__ == "__main__":
    main() 