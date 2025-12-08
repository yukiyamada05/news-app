from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import feedparser
import google.generativeai as genai
import os
from dotenv import load_dotenv
import requests
from io import BytesIO
import re

# Load environment variables
load_dotenv()

# Configure Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure Gemini API
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("Warning: Gemini API Key not found. Please set it in the .env file.")
else:
    genai.configure(api_key=api_key)

# RSS Feed URLs mapping
rss_feeds = {
    "wired": "https://wired.jp/rssfeeder/",
    "gizmodo": "https://www.gizmodo.jp/index.xml",
    "business": "https://rss.itmedia.co.jp/rss/2.0/business.xml"
}

def get_news_feed(url):
    """Fetches and parses the RSS feed."""
    try:
        # Fetch the feed with proper encoding handling
        response = requests.get(url, timeout=10)
        response.encoding = 'utf-8'
        
        # Parse the feed
        feed = feedparser.parse(BytesIO(response.content))
        return feed.entries
    except Exception as e:
        print(f"Error fetching feed: {e}")
        return []

def extract_image_from_entry(entry):
    """Extract image URL from RSS entry."""
    # Try different common image fields
    if hasattr(entry, 'media_content') and entry.media_content:
        for media in entry.media_content:
            if media.get('type', '').startswith('image/'):
                return media.get('url', '')
    
    if hasattr(entry, 'media_thumbnail') and entry.media_thumbnail:
        return entry.media_thumbnail[0].get('url', '')
    
    # Try to extract from summary/description HTML
    summary = entry.get('summary', '') or entry.get('description', '')
    if summary:
        img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', summary, re.IGNORECASE)
        if img_match:
            return img_match.group(1)
    
    return None

@app.route('/')
def index():
    """Serve the main HTML page."""
    return render_template('index.html')

@app.route('/api/news')
def get_news():
    """API endpoint to fetch news articles from RSS feed."""
    category = request.args.get('category', 'wired')
    
    if category not in rss_feeds:
        return jsonify({"error": f"Invalid category: {category}"}), 400
    
    feed_url = rss_feeds[category]
    entries = get_news_feed(feed_url)
    
    if not entries:
        return jsonify({"error": "Failed to fetch news feed"}), 500
    
    # Format articles for frontend
    articles = []
    for entry in entries[:20]:  # Limit to 20 articles
        article = {
            "title": entry.get('title', 'No title'),
            "link": entry.get('link', '#'),
            "summary": entry.get('summary', entry.get('description', '')),
            "published": entry.get('published', entry.get('updated', '')),
            "image": extract_image_from_entry(entry)
        }
        articles.append(article)
    
    return jsonify(articles)

@app.route('/api/tag', methods=['POST'])
def generate_tag():
    """API endpoint to generate tags using Gemini API."""
    if not api_key:
        return jsonify({"error": "Gemini API Key not configured"}), 500
    
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        # Generate tags using Gemini
        model = genai.GenerativeModel('gemini-pro')
        prompt = f"""以下のニュース記事のタイトルと概要に基づいて、適切なカテゴリタグを3つ生成してください。
タグは日本語で、カンマ区切りで出力してください。タグのみを出力し、説明は不要です。

記事内容:
{text}"""
        
        response = model.generate_content(prompt)
        tags_text = response.text.strip()
        
        # Parse tags (split by comma and clean up)
        tags = [tag.strip() for tag in tags_text.split(',') if tag.strip()]
        
        # Limit to 3 tags
        tags = tags[:3]
        
        return jsonify({"tags": tags})
    
    except Exception as e:
        print(f"Error generating tags: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
