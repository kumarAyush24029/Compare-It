import requests
from bs4 import BeautifulSoup
from difflib import SequenceMatcher
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def search_snapdeal(query, ref_price=None, price_tolerance=3000):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }

    search_url = f"https://www.snapdeal.com/search?keyword={query.replace(' ', '%20')}"

    try:
        res = requests.get(search_url, headers=headers, verify=False)
        res.raise_for_status()
    except requests.exceptions.RequestException as e:
        return {"available": False, "message": f"Failed to access Snapdeal: {str(e)}", "url": search_url}

    soup = BeautifulSoup(res.text, "html.parser")
    product_blocks = soup.find_all("div", class_="product-tuple-listing")

    if not product_blocks:
        return {"available": False, "message": "No products found on Snapdeal.", "url": search_url}

    best_match = None
    best_similarity = 0

    for product in product_blocks:
        title_elem = product.select_one("p.product-title")
        if not title_elem:
            continue
        title = title_elem.get_text(strip=True)

        similarity = SequenceMatcher(None, query.lower(), title.lower()).ratio()

        price_elem = product.select_one("span.product-price")
        if price_elem:
            price_text = price_elem.get_text(strip=True).replace("Rs.", "").replace(",", "").strip()
            try:
                price_val = int(price_text)
                price = f"₹{price_val}"
            except ValueError:
                price_val = None
                price = "Price not found"
        else:
            price_val = None
            price = "Price not found"

        # Get rating stars if available
        rating_elem = product.find("div", class_="filled-stars")
        if rating_elem and "style" in rating_elem.attrs:
            try:
                style_value = rating_elem["style"]
                rating_percent = int(style_value.split(":")[1].replace("%", "").replace(";", "").strip())
                rating = f"{round(rating_percent / 20, 1)} out of 5"
            except:
                rating = "Rating not found"
        else:
            rating = "Rating not found"

        img_elem = product.select_one("img")
        image_url = img_elem.get("src") or img_elem.get("data-src")
        if image_url and not image_url.startswith("http"):
            image_url = "https:" + image_url
        elif not image_url:
            image_url = "Image not found"

        product_url = product.find("a", href=True)["href"]

        # First priority: similarity >= 0.6 and price within range (if given)
        if similarity >= 0.6 and (not ref_price or abs(price_val - ref_price) <= price_tolerance):
            return {
                "available": True,
                "title": title,
                "price": price,
                "rating": rating,
                "image": image_url,
                "url": product_url
            }

        # Keep track of highest similarity anyway
        if similarity > best_similarity:
            best_similarity = similarity
            best_match = {
                "available": True,
                "title": title,
                "price": price,
                "rating": rating,
                "image": image_url,
                "url": product_url
            }

    # Fallback: return best match even if similarity was low
    if best_match:
        best_match["note"] = "Fallback to best match due to no strong match."
        return best_match

    return {
        "available": False,
        "message": "No products matched or available.",
        "url": search_url
    }

#ṇExample usage
if __name__ == "__main__":
     print(search_snapdeal("nivia basketball shoes"))