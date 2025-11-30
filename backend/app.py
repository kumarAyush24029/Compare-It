from flask import Flask, request, jsonify
from flask_cors import CORS
from amazon_scraper import search_amazon
from snapdeal_scraper import search_snapdeal
from flipkart_scraper import search_flipkart

# Adjust these paths based on your actual directory structure
app = Flask(__name__)           # URL prefix for static files
CORS(app)

@app.route('/')
def serve_index():
    # Return the index.html from the frontend directory
    return "Flask is running"

@app.route('/compare', methods=['GET'])
def compare():
    query = request.args.get("query")
    if not query:
        return jsonify({"error": "Query parameter is required"}), 400

    amazon_result = search_amazon(query)
    flipkart_result = search_flipkart(query)
    snapdeal_result = search_snapdeal(query)

    return jsonify({
        "amazon": amazon_result,
        "flipkart": flipkart_result,
        'snapdeal' : snapdeal_result
    })

if __name__ == "__main__":
    app.run(debug=True, port=8000)  # Specify port 8000 to match your URLs