import requests
from bs4 import BeautifulSoup
import urllib.parse
import re
import time
import json

# Your ScrapingBee API key
SCRAPING_BEE_API_KEY = "LTDP8L7YVYQDM0G3KPM5RM9O07WHYLUBRJN49KP9YWPL3PKIX7U2SMZJIKVBVMTOB0VEDSWP2OIZAXC9"

def search_flipkart(keyword, attempt=1, max_retries=3):
    encoded_keyword = urllib.parse.quote(keyword)
    target_url = f"https://www.flipkart.com/search?q={encoded_keyword}&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off"

    print(f"Searching URL via ScrapingBee: {target_url}")
    print(f"Attempt {attempt} of {max_retries}")

    api_url = "https://app.scrapingbee.com/api/v1/"
    
    params = {
        'api_key': SCRAPING_BEE_API_KEY,
        'url': target_url,
        'premium_proxy': 'true',
        'country_code': 'in',
        'render_js': 'false',
        'wait': '2000'
    }

    try:
        response = requests.get(api_url, params=params, timeout=30)
        
        if response.status_code != 200:
            if attempt < max_retries:
                wait_time = 2 ** attempt
                print(f"ScrapingBee API error: {response.status_code}. Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                return search_flipkart(keyword, attempt + 1, max_retries)
            else:
                return {
                    "available": False,
                    "message": f"ScrapingBee API error: {response.status_code}. Credits may be exhausted."
                }
        
        with open("backend/flipkart_response.html", "w", encoding="utf-8") as f:
            f.write(response.text)
            
        print("Response saved to flipkart_response.html for debugging")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        no_results = soup.find("div", string=re.compile("Sorry, no results found"))
        if no_results:
            return {
                "available": False,
                "message": "No products found for this keyword"
            }

        product_link = None
        product_url = None
        product_title = None
        image_url = None
        
        all_links = soup.find_all("a", href=re.compile("/p/"))
        if all_links:
            product_link = all_links[0]
            full_url = "https://www.flipkart.com" + product_link.get("href")
            product_url = full_url.split('?')[0] if '?' in full_url else full_url
            print(f"Found product link: {product_url}")

            # Get product title (updated here to get clean title)
            img_tag = product_link.find("img")
            if img_tag and img_tag.get("alt"):
                product_title = img_tag.get("alt").strip()
                print(f"Found product title from img alt: {product_title}")
            elif product_link.text:
                product_title = product_link.text.strip()
                print(f"Found product title from link text: {product_title}")

            # Get image inside the product link
            if img_tag and img_tag.get("data-src"):  # Look for 'data-src' attribute
                image_url = img_tag.get("data-src")
                print(f"Found product image: {image_url}")
            elif img_tag and img_tag.get("src"):  # Fallback to 'src' attribute
                image_url = img_tag.get("src")
                print(f"Found product image: {image_url}")
        
        if not product_url:
            return {
                "available": False,
                "message": "Product link not found - HTML structure may have changed"
            }
        
        price = "Price not available"
        
        price_element = soup.select_one("div.Nx9bqj.CxhGGd")
        if price_element:
            price = price_element.text.strip()
            print(f"Found price with Nx9bqj CxhGGd class: {price}")
        else:
            price_element = soup.find("div", class_=lambda c: c and ("Nx9bqj" in c.split() or "CxhGGd" in c.split()))
            if price_element:
                price = price_element.text.strip()
                print(f"Found price with partial class match: {price}")
            else:
                price_classes = ["_30jeq3", "_1_WHN1", "a-price-whole"]
                for price_class in price_classes:
                    price_element = soup.find("div", {"class": price_class})
                    if price_element:
                        price = price_element.text.strip()
                        print(f"Found price with fallback class: {price}")
                        break
                        
                if price == "Price not available":
                    rupee_elements = [elem for elem in soup.find_all(["div", "span"]) if elem.text and "₹" in elem.text]
                    if rupee_elements:
                        price = rupee_elements[0].text.strip()
                        print(f"Found price with ₹ symbol search: {price}")

        rating = "Rating not available"
        
        rating_element = soup.select_one("div.XQDdHH")
        if rating_element:
            rating_text = rating_element.text.strip()
            rating_match = re.search(r'\d+(\.\d+)?', rating_text)
            rating_value = rating_match.group() if rating_match else rating_text
            rating = f"{rating_value} out of 5 stars"
            print(f"Found rating with XQDdHH class: {rating}")
        else:
            rating_classes = ["_3LWZlK", "_2_R_DZ", "_1lRcqv"]
            for rating_class in rating_classes:
                rating_element = soup.find("div", {"class": rating_class})
                if rating_element:
                    rating_text = rating_element.text.strip()
                    rating_match = re.search(r'\d+(\.\d+)?', rating_text)
                    rating_value = rating_match.group() if rating_match else rating_text
                    rating = f"{rating_value} out of 5 stars"
                    print(f"Found rating with fallback class: {rating}")
                    break

            if rating == "Rating not available":
                star_elements = [elem for elem in soup.find_all(["div", "span"]) if elem.text and "★" in elem.text]
                if star_elements:
                    rating_text = star_elements[0].text.strip()
                    rating_match = re.search(r'\d+(\.\d+)?', rating_text)
                    rating_value = rating_match.group() if rating_match else rating_text
                    rating = f"{rating_value} out of 5 stars"
                    print(f"Found rating with ★ symbol search: {rating}")

        return {
            "available": True,
            "url": product_url,
            "title": product_title,
            "price": price,
            "rating": rating,
            "image": image_url
        }
        
    except requests.exceptions.RequestException as e:
        if attempt < max_retries:
            wait_time = 2 ** attempt
            print(f"Error: {str(e)}. Retrying in {wait_time} seconds...")
            time.sleep(wait_time)
            return search_flipkart(keyword, attempt + 1, max_retries)
        else:
            return {
                "available": False,
                "message": f"Error making request after {max_retries} attempts: {str(e)}"
            }
    except Exception as e:
        import traceback
        return {
            "available": False,
            "message": f"An error occurred: {str(e)}\n{traceback.format_exc()}"
        }

def check_api_credits():
    try:
        response = requests.get(
            f"https://app.scrapingbee.com/api/v1/usage?api_key={SCRAPING_BEE_API_KEY}"
        )
        if response.status_code == 200:
            data = response.json()
            print(f"Credits used: {data.get('used_credits', 'unknown')}")
            print(f"Credits remaining: {data.get('remaining_credits', 'unknown')}")
            return True
        else:
            print(f"Failed to check API credits: {response.status_code}")
            return False
    except Exception as e:
        print(f"Error checking API credits: {str(e)}")
        return False

def main():
    print("Flipkart Product Availability Checker (using ScrapingBee API)")
    print("----------------------------------------------------------")
    
    check_api_credits()
    
    while True:
        keyword = input("\nEnter product keyword (or 'exit' to quit): ")
        if keyword.lower() == 'exit':
            break
            
        print(f"\nSearching for: {keyword}")
        
        try:
            result = search_flipkart(keyword)
            
            if result["available"]:
                print("Product Available: Yes")
                print(f"Product Title: {result['title']}")
                print(f"Product URL: {result['url']}")
                print(f"Price: {result['price']}")
                print(f"Rating: {result['rating']}")
                print(f"Image URL: {result['image']}")
            else:
                print("Product Available: No")
                print(f"Reason: {result['message']}")
        except Exception as e:
            print(f"An unexpected error occurred: {str(e)}")
            
        time.sleep(2)

# if __name__ == "__main__":
#     main()