import requests
from bs4 import BeautifulSoup
import time

print("🔍 REAL SCENARIO: Scraping ALL Jumia smartphones...\n")

url = "https://www.jumia.co.ke/smartphones/"
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

start_time = time.time()

try:
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, 'html.parser')

    product_cards = soup.find_all('article', class_='prd')

    print(f"📊 TOTAL PRODUCTS ON PAGE: {len(product_cards)}")
    print(f"⏱️  Page load time: {time.time() - start_time:.2f} seconds\n")
    print("=" * 80)

    successful = 0
    failed = 0
    products_data = []

    for i, card in enumerate(product_cards, 1):
        try:
            link_tag = card.find('a', class_='core')
            
            if link_tag:
                name = link_tag.get('data-ga4-item_name', 'Name not found')
                link = "https://www.jumia.co.ke" + link_tag['href']
                price_tag = card.find('div', class_='prc')
                price = price_tag.text.strip() if price_tag else "Price not found"
                brand = link_tag.get('data-ga4-item_brand', 'Unknown')
                
                products_data.append({
                    'name': name,
                    'price': price,
                    'brand': brand,
                    'link': link
                })
                
                successful += 1
                
                if i % 10 == 0:
                    print(f"✅ Processed {i}/{len(product_cards)} products...")
            else:
                failed += 1
                
        except Exception as e:
            failed += 1
            print(f"❌ Error on product #{i}: {str(e)}")

    # FORCE print results (added flush=True)
    print("\n" + "=" * 80, flush=True)
    print("📊 EXTRACTION RESULTS:", flush=True)
    print("=" * 80, flush=True)
    print(f"✅ Successful: {successful}/{len(product_cards)} ({successful/len(product_cards)*100:.1f}%)", flush=True)
    print(f"❌ Failed: {failed}/{len(product_cards)} ({failed/len(product_cards)*100:.1f}%)", flush=True)
    print(f"⏱️  Total time: {time.time() - start_time:.2f} seconds", flush=True)

    print("\n🔍 FIRST 5 PRODUCTS EXTRACTED:", flush=True)
    print("=" * 80, flush=True)
    for i, product in enumerate(products_data[:5], 1):
        print(f"\n#{i} - {product['brand']}", flush=True)
        print(f"📱 {product['name']}", flush=True)
        print(f"💰 {product['price']}", flush=True)
        print(f"🔗 {product['link'][:70]}...", flush=True)

    print("\n✅ SCRAPING COMPLETE!", flush=True)

except Exception as e:
    print(f"\n❌ FATAL ERROR: {str(e)}", flush=True)
    import traceback
    traceback.print_exc()