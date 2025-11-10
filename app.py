import os
from flask import Flask, render_template, request, redirect, url_for, flash
import requests
from dotenv import load_dotenv

# Load .env variables
load_dotenv()

NEWSAPI_KEY = os.getenv('NEWSAPI_KEY')
if not NEWSAPI_KEY:
    raise RuntimeError('NEWSAPI_KEY not found. Please set it in your .env file')

BASE_URL = "https://api.currentsapi.services/v1/latest-news"

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET', 'dev_secret_for_local')

# Available news categories in Currents API
CATEGORIES = [
    'business', 'entertainment', 'general',
    'health', 'science', 'sports', 'technology'
]

def fetch_top_headlines(category=None, q=None, page_size=20):
    """Fetch top headlines from Currents API with optional category or search query."""
    params = {
        'apiKey': NEWSAPI_KEY,
        'language': 'en',
        'limit': page_size
    }
    if category:
        params['category'] = category
    if q:
        params['keywords'] = q

    resp = requests.get(BASE_URL, params=params, timeout=10)
    if resp.status_code != 200:
        return None, f"Currents API error: {resp.status_code}"

    data = resp.json()
    articles = data.get('news', [])
    if not articles:
        return None, "No articles found"

    return articles, None

@app.route('/')
def home():
    category = request.args.get('category')
    q = request.args.get('q')

    if q:
        articles, error = fetch_top_headlines(q=q)
    else:
        articles, error = fetch_top_headlines(category=category)

    if error:
        flash(error, 'danger')
        articles = []

    return render_template(
        'index.html',
        articles=articles,
        categories=CATEGORIES,
        selected_category=category,
        query=q
    )

@app.route('/search')
def search():
    q = request.args.get('q', '').strip()
    if not q:
        flash('Please enter a search term', 'warning')
        return redirect(url_for('home'))

    articles, error = fetch_top_headlines(q=q)
    if error:
        flash(error, 'danger')
        articles = []

    return render_template(
        'index.html',
        articles=articles,
        categories=CATEGORIES,
        query=q
    )

if __name__ == '__main__':
    # Run locally
    app.run(debug=True, host='0.0.0.0', port=5000)
