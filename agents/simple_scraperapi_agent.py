"""
Simple ScraperAPI Agent - Uses ScraperAPI to get JSON product data from retail sites.
Follows the workflow: query → ScraperAPI → JSON → filter → return products
"""

import os
import asyncio
import aiohttp
from typing import List, Dict, Optional
from urllib.parse import quote_plus


class SimpleScraperAPIAgent:
    def __init__(self):
        self.scraperapi_key = os.getenv('SCRAPEAPI_KEY')
        if not self.scraperapi_key:
            raise ValueError("SCRAPEAPI_KEY environment variable is required")
        
        # Predefined retail URLs for fashion - mix of Indian and US stores
        self.retail_urls = {
            'lashkaraa': 'https://www.lashkaraa.com',
            'pernia': 'https://www.perniaspopupshop.com',
            'asos': 'https://www.asos.com/us/',
            'macys': 'https://www.macys.com/shop/womens-clothing/dresses',
            'bloomingdales': 'https://www.bloomingdales.com/shop/womens-clothing/dresses',
            'nordstrom': 'https://www.nordstrom.com/browse/women/clothing/dresses',
            'clublondon': 'https://clubllondon.us',
            'ohpolly': 'https://us.ohpolly.com/collections/dresses?_gl=1*1danccs*_up*MQ..*_gs*MQ..&gclid=Cj0KCQjwhO3DBhDkARIsANxrhTq48k3EuUoVb88mpdWtH2QVcL17VBopMtG-3Tmc6rs_aZEEoEpWuXMaAkEFEALw_wcB&gbraid=0AAAAApbXAAmM9Y3Z9EqueZB8Muq8dTLX0'
        }

    async def search(self, context: Dict) -> List[Dict]:
        """
        Main search method that follows the workflow:
        query → ScraperAPI → JSON → filter → return products
        """
        print(f"[DEBUG] Searching with context: {context}")
        
        # 1. Generate search query from context
        search_query = self._generate_search_query(context)
        print(f"[DEBUG] Generated query: {search_query}")
        
        all_products = []
        
        # 2. Query each retail site using ScraperAPI
        for site_name, url_template in self.retail_urls.items():
            try:
                products = await self._scrape_site(site_name, url_template, search_query)
                all_products.extend(products)
                print(f"[DEBUG] {site_name}: {len(products)} products")
                
                # Add delay between requests
                await asyncio.sleep(1)
                
            except Exception as e:
                print(f"[DEBUG] Error scraping {site_name}: {e}")
                continue
        
        # 3. Filter products based on context
        filtered_products = self._filter_products(all_products, context)
        print(f"[DEBUG] Total products after filtering: {len(filtered_products)}")
        
        return filtered_products[:9]  # Return top 9 products

    def _generate_search_query(self, context: Dict) -> str:
        """Generate a search query from the context."""
        parts = []
        
        # Add type (dress, lehenga, saree, etc.)
        if context.get('type'):
            parts.append(context['type'])
        
        # Add color
        if context.get('color'):
            parts.append(context['color'])
        
        # Add style
        if context.get('style'):
            parts.append(context['style'])
        
        # Add event
        if context.get('event'):
            parts.append(context['event'])
        
        # Default to 'dress' if no specific type
        if not parts:
            parts = ['dress']
        
        return ' '.join(parts)

    async def _scrape_site(self, site_name: str, url_template: str, query: str) -> List[Dict]:
        """Scrape a single site using ScraperAPI with safe JSON/HTML handling."""
        try:
            # Build the target URL
            target_url = url_template.format(query=quote_plus(query))
            print(f"[DEBUG] Scraping {site_name}: {target_url}")
            
            # ScraperAPI parameters
            params = {
                'api_key': self.scraperapi_key,
                'url': target_url,
                'render': 'true',  # Enable JavaScript rendering
                'autoparse': 'true',  # Try to return structured JSON
                'country_code': 'in',  # India
                'session_number': '1'
            }
            
            # Make request to ScraperAPI
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    'https://api.scraperapi.com/',
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as response:
                    response.raise_for_status()
                    
                    # Check content type to determine response format
                    content_type = response.headers.get('content-type', '')
                    print(f"[DEBUG] {site_name} content-type: {content_type}")
                    
                    if 'application/json' in content_type:
                        # ✅ Use structured JSON data
                        data = await response.json()
                        products = self._extract_products_from_json(data, site_name)
                        print(f"[DEBUG] {site_name}: Using JSON data, found {len(products)} products")
                        return products
                    else:
                        # ⚠️ Fall back to HTML parsing
                        html = await response.text()
                        print(f"[DEBUG] {site_name}: Falling back to HTML parsing")
                        products = self._extract_products_from_html(html, site_name)
                        print(f"[DEBUG] {site_name}: Using HTML data, found {len(products)} products")
                        return products
                    
        except Exception as e:
            print(f"[DEBUG] Error scraping {site_name}: {e}")
            return []

    def _extract_products_from_json(self, data: Dict, site_name: str) -> List[Dict]:
        """Extract products from ScraperAPI JSON response."""
        products = []
        
        # Handle different JSON structures from ScraperAPI
        items = (
            data.get('products', []) or 
            data.get('results', []) or 
            data.get('items', []) or 
            data.get('data', []) or 
            []
        )
        
        for item in items:
            try:
                raw_price = item.get('price') or item.get('cost') or 'Price not available'
                normalized_price = self._normalize_price_to_usd(str(raw_price))
                
                product = {
                    'title': item.get('title') or item.get('name') or 'No Title',
                    'price': normalized_price,
                    'image_url': item.get('image') or item.get('image_url') or item.get('img') or '',
                    'url': item.get('url') or item.get('link') or item.get('href') or '',
                    'source': site_name.capitalize(),
                    'description': item.get('description') or '',
                    'designer': item.get('designer') or item.get('brand') or '',
                    'category': item.get('category') or ''
                }
                
                # Only add if we have at least a title and image
                if product['title'] and product['image_url']:
                    products.append(product)
                    
            except Exception as e:
                print(f"[DEBUG] Error extracting product: {e}")
                continue
        
        return products

    def _extract_products_from_html(self, html: str, site_name: str) -> List[Dict]:
        """Extract products from HTML using BeautifulSoup."""
        try:
            from bs4 import BeautifulSoup
            
            soup = BeautifulSoup(html, 'html.parser')
            products = []
            
            # Common selectors for product cards
            product_selectors = [
                '[class*="product"]',
                '[class*="item"]',
                '[class*="card"]',
                '.product',
                '.item',
                '.card',
                'article'
            ]
            
            # Find product cards
            product_cards = []
            for selector in product_selectors:
                cards = soup.select(selector)
                if cards:
                    product_cards = cards[:20]  # Limit to 20 products
                    break
            
            # Extract product information from each card
            for card in product_cards:
                try:
                    product = self._extract_product_from_card(card, site_name)
                    if product:
                        products.append(product)
                except Exception as e:
                    print(f"[DEBUG] Error extracting product from card: {e}")
                    continue
            
            return products
            
        except Exception as e:
            print(f"[DEBUG] Error parsing HTML: {e}")
            return []

    def _extract_product_from_card(self, card, site_name: str) -> Optional[Dict]:
        """Extract product information from a card element."""
        try:
            # Extract title
            title_selectors = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', '.title', '.name', '[class*="title"]', '[class*="name"]']
            title = ""
            for selector in title_selectors:
                element = card.select_one(selector)
                if element:
                    title = element.get_text(strip=True)
                    if title and len(title) > 3:
                        break
            
            # Extract price
            price_selectors = ['.price', '.cost', '.amount', '[class*="price"]', '[class*="cost"]']
            price = "Price not available"
            for selector in price_selectors:
                element = card.select_one(selector)
                if element:
                    price_text = element.get_text(strip=True)
                    if price_text and any(char.isdigit() for char in price_text):
                        price = price_text
                        break
            
            # Normalize price to USD
            normalized_price = self._normalize_price_to_usd(price)
            
            # Extract image
            img_selectors = ['img[src*="product"]', '.product-image img', 'img']
            image_url = ""
            for selector in img_selectors:
                img = card.select_one(selector)
                if img:
                    src = img.get('src') or img.get('data-src')
                    if src:
                        image_url = src
                        break
            
            # Extract URL
            url_selectors = ['a[href*="product"]', '.product-card a', 'a']
            url = ""
            for selector in url_selectors:
                link = card.select_one(selector)
                if link:
                    href = link.get('href')
                    if href:
                        url = href
                        break
            
            # Only return if we have at least title and image
            if title and image_url:
                return {
                    'title': title,
                    'price': normalized_price,
                    'image_url': image_url,
                    'url': url,
                    'source': site_name.capitalize(),
                    'description': '',
                    'designer': '',
                    'category': ''
                }
            
            return None
            
        except Exception as e:
            print(f"[DEBUG] Error extracting product from card: {e}")
            return None

    def _normalize_price_to_usd(self, price_text: str) -> str:
        """Convert any currency to USD format."""
        try:
            import re
            
            # Remove extra whitespace and normalize
            price_text = price_text.strip()
            
            # Extract the first number found (usually the main price)
            numbers = re.findall(r'[\d,]+\.?\d*', price_text)
            if not numbers:
                return "Price not available"
            
            # Take the first number and clean it
            main_price = numbers[0].replace(',', '')
            
            # Check if it's already in USD
            if '$' in price_text or 'USD' in price_text.upper():
                return f"${main_price}"
            
            # Check if it's in INR (Indian Rupees)
            if '₹' in price_text or 'INR' in price_text.upper():
                # Rough conversion: 1 USD ≈ 83 INR (approximate)
                try:
                    inr_amount = float(main_price)
                    usd_amount = inr_amount / 83
                    return f"${usd_amount:.2f}"
                except:
                    return f"${main_price}"
            
            # Check if it's in EUR
            if '€' in price_text or 'EUR' in price_text.upper():
                # Rough conversion: 1 USD ≈ 0.85 EUR
                try:
                    eur_amount = float(main_price)
                    usd_amount = eur_amount / 0.85
                    return f"${usd_amount:.2f}"
                except:
                    return f"${main_price}"
            
            # Check if it's in GBP
            if '£' in price_text or 'GBP' in price_text.upper():
                # Rough conversion: 1 USD ≈ 0.75 GBP
                try:
                    gbp_amount = float(main_price)
                    usd_amount = gbp_amount / 0.75
                    return f"${usd_amount:.2f}"
                except:
                    return f"${main_price}"
            
            # If no currency symbol found, assume it's already USD or add $ prefix
            if main_price.replace('.', '').isdigit():
                return f"${main_price}"
            
            return f"${main_price}"
            
        except Exception as e:
            print(f"[DEBUG] Error normalizing price '{price_text}': {e}")
            return "Price not available"

    def _filter_products(self, products: List[Dict], context: Dict) -> List[Dict]:
        """Filter products based on context criteria."""
        filtered = []
        
        for product in products:
            # Check if product matches context criteria
            if self._product_matches_context(product, context):
                filtered.append(product)
        
        return filtered

    def _product_matches_context(self, product: Dict, context: Dict) -> bool:
        """Check if a product matches the context criteria."""
        title_lower = product['title'].lower()
        
        # For now, let's be more lenient and return most products
        # We can make this more sophisticated later
        return True
        
        # TODO: Implement smarter filtering
        # Check type (dress, lehenga, saree, etc.)
        # if context.get('type'):
        #     type_lower = context['type'].lower()
        #     if type_lower not in title_lower:
        #         return False
        
        # # Check color
        # if context.get('color'):
        #     color_lower = context['color'].lower()
        #     if color_lower not in title_lower:
        #         return False
        
        # # Check style
        # if context.get('style'):
        #     style_lower = context['style'].lower()
        #     if style_lower not in title_lower:
        #         return False
        
        # # Check budget (simple price filtering)
        # if context.get('budget'):
        #     try:
        #         budget_str = context['budget'].replace('$', '').replace(',', '')
        #         budget = float(budget_str)
                
        #         # Extract price from product
        #         price_str = product['price'].replace('$', '').replace(',', '').replace('₹', '')
        #         if price_str and price_str != 'Price not available':
        #             price = float(price_str)
        #             if price > budget:
        #             return False
        #     except:
        #         pass  # Skip price filtering if parsing fails
        
        # return True

    async def test_scraping(self, query: str = "pink lehenga") -> List[Dict]:
        """Test method to verify scraping works."""
        print(f"[TEST] Testing with query: {query}")
        
        test_context = {
            'type': 'lehenga',
            'color': 'pink'
        }
        
        results = await self.search(test_context)
        print(f"[TEST] Found {len(results)} products")
        
        for i, product in enumerate(results[:3], 1):
            print(f"[TEST] {i}. {product['title']}")
            print(f"     Price: {product['price']}")
            print(f"     Source: {product['source']}")
            print()
        
        return results 