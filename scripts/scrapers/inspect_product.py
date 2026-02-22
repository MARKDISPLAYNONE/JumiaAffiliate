import requests
from bs4 import BeautifulSoup

print("🔍 Inspecting Jumia product page HTML...\n")

# Use one of the product URLs from database
url = "https://www.jumia.co.ke/kxd-13c-4g-6.8-128gb-12gb-ram-13mp-5000mah-4g-network-dual-sim-with-hard-rubber-cover-black-325794631.html"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.content, 'html.parser')

print(f"Status: {response.status_code}")
print(f"Page size: {len(response.content)} bytes\n")

# Find ALL img tags
all_imgs = soup.find_all('img')
print(f"Total <img> tags found: {len(all_imgs)}\n")

print("=" * 80)
print("FIRST 5 IMAGE TAGS:")
print("=" * 80)

for i, img in enumerate(all_imgs[:5], 1):
    print(f"\nImage {i}:")
    print(f"  Classes: {img.get('class')}")
    print(f"  src: {img.get('src')}")
    print(f"  data-src: {img.get('data-src')}")
    print(f"  alt: {img.get('alt')}")

# Also check for picture tags
pictures = soup.find_all('picture')
print(f"\n\nTotal <picture> tags found: {len(pictures)}")

if len(pictures) > 0:
    print("\nFIRST PICTURE TAG:")
    print(pictures[0].prettify()[:500])

# Check for gallery divs
gallery = soup.find_all('div', class_=lambda x: x and ('gallery' in x.lower() or 'image' in x.lower()))
print(f"\n\nGallery/Image divs found: {len(gallery)}")

if len(gallery) > 0:
    print("\nFIRST GALLERY DIV:")
    print(gallery[0].prettify()[:800])