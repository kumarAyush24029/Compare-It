import requests
from bs4 import BeautifulSoup
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

SCRAPINGBEE_API_KEY = "LTDP8L7YVYQDM0G3KPM5RM9O07WHYLUBRJN49KP9YWPL3PKIX7U2SMZJIKVBVMTOB0VEDSWP2OIZAXC9"

def search_amazon(query):
    search_url = f"https://www.amazon.in/s?k={query.replace(' ', '+')}"
    
    api_url = "https://app.scrapingbee.com/api/v1/"
    params = {
        "api_key": SCRAPINGBEE_API_KEY,
        "url": search_url,
        "render_js": "true"
    }

    response = requests.get(api_url, params=params, verify=False)

    if response.status_code != 200:
        return {"available": False, "message": "Failed to fetch data from Amazon", "url": search_url}

    soup = BeautifulSoup(response.text, "html.parser")
    results = soup.find_all("div", {"data-component-type": "s-search-result"})

    if not results:
        return {"available": False, "message": "No products found", "url": search_url}

    candidates = []

    # Split keyword into brand and other parts
    parts = query.lower().split()
    brand = parts[0] if parts else ""
    keywords = set(parts[1:])  # remove brand

    for result in results:
        image_elem = result.select_one("img.s-image")
        title = image_elem["alt"].strip() if image_elem and image_elem.has_attr("alt") else None

        if not title:
            continue

        title_lower = title.lower()

        # Check if brand and other keywords exist in title
        if brand in title_lower and all(word in title_lower for word in keywords):
            price_elem = result.select_one("span.a-price span.a-offscreen")
            if not price_elem:
                price_whole = result.select_one("span.a-price-whole")
                price_fraction = result.select_one("span.a-price-fraction")
                if price_whole and price_fraction:
                    price = f"₹{price_whole.get_text(strip=True)}.{price_fraction.get_text(strip=True)}"
                elif price_whole:
                    price = f"₹{price_whole.get_text(strip=True)}"
                else:
                    price = "Price not found"
            else:
                price = price_elem.get_text(strip=True)

            rating_elem = result.select_one("span.a-icon-alt")
            rating = rating_elem.get_text(strip=True) if rating_elem else "Rating not found"

            image_url = image_elem["src"] if image_elem else "Image not found"

            candidates.append({
                "title": title,
                "price": price,
                "rating": rating,
                "image": image_url
            })

    if candidates:
        for product in candidates:
            if "out of stock" in product["title"].lower() or "unavailable" in product["title"].lower():
                continue
        best_match = candidates[0]
        best_match["available"] = True
        best_match["url"] = search_url
        return best_match

    return {
        "available": False,
        "message": "Product not available or not found",
        "url": search_url
    }
