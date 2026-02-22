import requests
from bs4 import BeautifulSoup

print("🔍 Testing Amazon homepage access...\n")

url = "https://www.amazon.com/"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}

try:
    response = requests.get(url, headers=headers, timeout=15)
    
    print(f"Status Code: {response.status_code}")
    print(f"Page Size: {len(response.content):,} bytes\n")
    
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Check if we got real Amazon page or bot check
    page_title = soup.title.string if soup.title else "No title"
    print(f"Page Title: {page_title}\n")
    
    # Look for common Amazon elements
    nav_bar = soup.find('div', id='nav-belt')
    search_box = soup.find('input', id='twotabsearchtextbox')
    
    print("=" * 80)
    print("DETECTION RESULTS:")
    print("=" * 80)
    
    if nav_bar:
        print("✅ Navigation bar found (real Amazon page)")
    else:
        print("❌ Navigation bar NOT found")
    
    if search_box:
        print("✅ Search box found (real Amazon page)")
    else:
        print("❌ Search box NOT found")
    
    # Check for bot detection keywords
    page_text = soup.get_text().lower()
    
    if 'captcha' in page_text or 'robot' in page_text or 'automated' in page_text:
        print("❌ Bot detection triggered")
        print(f"\n🔍 Page contains: {page_text[:500]}")
    else:
        print("✅ No obvious bot detection")
    
    print("\n" + "=" * 80)
    
    if nav_bar and search_box:
        print("✅ SUCCESS! We can access Amazon")
        print("\n📦 Let's try to find 'Today's Deals' or featured products...")
        
        # Try to find any product links
        product_links = soup.find_all('a', href=True)
        product_links = [link for link in product_links if '/dp/' in link['href'] or '/gp/product/' in link['href']]
        
        print(f"Found {len(product_links)} product links on homepage")
        
        if len(product_links) > 0:
            print("\n🎯 First 3 product links:")
            for i, link in enumerate(product_links[:3], 1):
                print(f"{i}. {link['href']}")
    else:
        print("❌ BLOCKED - Amazon served us a restricted page")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()