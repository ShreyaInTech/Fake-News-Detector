import requests
import streamlit as st
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

class NewsAPI:
    """Handles integration with NewsAPI for fetching latest news"""
    
    def __init__(self):
        # You can get a free API key from https://newsapi.org/
        self.api_key = st.secrets.get("NEWS_API_KEY", "demo_key")
        self.base_url = "https://newsapi.org/v2"
        
    def get_top_headlines(self, country: str = "us", category: str = "general", 
                         page_size: int = 10) -> List[Dict[str, Any]]:
        """Get top headlines from NewsAPI"""
        try:
            if self.api_key == "demo_key":
                # Return sample data for demo
                return self._get_sample_headlines()
            
            url = f"{self.base_url}/top-headlines"
            params = {
                'country': country,
                'category': category,
                'pageSize': page_size,
                'apiKey': self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data['status'] == 'ok':
                articles = data['articles']
                # Clean and format articles
                cleaned_articles = []
                for article in articles:
                    if article['title'] and article['title'] != '[Removed]':
                        cleaned_articles.append({
                            'title': article['title'],
                            'description': article.get('description', ''),
                            'url': article.get('url', ''),
                            'source': article.get('source', {}).get('name', 'Unknown'),
                            'published_at': article.get('publishedAt', ''),
                            'content': article.get('content', '')
                        })
                
                return cleaned_articles
            else:
                st.warning("NewsAPI returned an error. Using sample data.")
                return self._get_sample_headlines()
                
        except Exception as e:
            st.warning(f"Failed to fetch news from API: {str(e)}. Using sample data.")
            return self._get_sample_headlines()
    
    def search_news(self, query: str, language: str = "en", 
                    sort_by: str = "relevancy", page_size: int = 10) -> List[Dict[str, Any]]:
        """Search for news articles"""
        try:
            if self.api_key == "demo_key":
                # Return sample data for demo
                return self._get_sample_headlines()
            
            url = f"{self.base_url}/everything"
            params = {
                'q': query,
                'language': language,
                'sortBy': sort_by,
                'pageSize': page_size,
                'apiKey': self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data['status'] == 'ok':
                articles = data['articles']
                # Clean and format articles
                cleaned_articles = []
                for article in articles:
                    if article['title'] and article['title'] != '[Removed]':
                        cleaned_articles.append({
                            'title': article['title'],
                            'description': article.get('description', ''),
                            'url': article.get('url', ''),
                            'source': article.get('source', {}).get('name', 'Unknown'),
                            'published_at': article.get('publishedAt', ''),
                            'content': article.get('content', '')
                        })
                
                return cleaned_articles
            else:
                st.warning("NewsAPI returned an error. Using sample data.")
                return self._get_sample_headlines()
                
        except Exception as e:
            st.warning(f"Failed to search news: {str(e)}. Using sample data.")
            return self._get_sample_headlines()
    
    def get_news_categories(self) -> List[str]:
        """Get available news categories"""
        return [
            "general", "business", "technology", "entertainment", 
            "health", "science", "sports", "politics"
        ]
    
    def get_available_countries(self) -> List[str]:
        """Get available country codes"""
        return [
            "us", "gb", "ca", "au", "de", "fr", "it", "es", 
            "in", "jp", "br", "mx", "cn", "ru", "kr"
        ]
    
    def _get_sample_headlines(self) -> List[Dict[str, Any]]:
        """Return sample headlines for demo purposes"""
        return [
            {
                'title': 'Scientists Discover New Species of Butterfly in Amazon Rainforest',
                'description': 'Researchers have identified a previously unknown species of butterfly with unique wing patterns.',
                'url': 'https://example.com/butterfly-discovery',
                'source': 'Science Daily',
                'published_at': datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ'),
                'content': 'A team of scientists working in the Amazon rainforest has discovered a new species of butterfly...'
            },
            {
                'title': 'Local Restaurant Wins Award for Best Cuisine in Region',
                'description': 'The family-owned establishment has been recognized for its innovative menu and exceptional service.',
                'url': 'https://example.com/restaurant-award',
                'source': 'Local News',
                'published_at': (datetime.now() - timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M:%SZ'),
                'content': 'A local restaurant known for its farm-to-table approach has won the prestigious...'
            },
            {
                'title': 'New Study Shows Benefits of Exercise on Mental Health',
                'description': 'Research indicates that regular physical activity can significantly improve mood and reduce stress.',
                'url': 'https://example.com/exercise-mental-health',
                'source': 'Health Journal',
                'published_at': (datetime.now() - timedelta(hours=4)).strftime('%Y-%m-%dT%H:%M:%SZ'),
                'content': 'A comprehensive study involving over 10,000 participants has revealed...'
            },
            {
                'title': 'Company Reports Strong Quarterly Earnings Growth',
                'description': 'The technology firm exceeded analyst expectations with a 25% increase in revenue.',
                'url': 'https://example.com/company-earnings',
                'source': 'Business Times',
                'published_at': (datetime.now() - timedelta(hours=6)).strftime('%Y-%m-%dT%H:%M:%SZ'),
                'content': 'The company announced its quarterly financial results today, showing...'
            },
            {
                'title': 'City Council Approves New Park Construction Project',
                'description': 'The $2 million project will create a new recreational area for local residents.',
                'url': 'https://example.com/park-construction',
                'source': 'City News',
                'published_at': (datetime.now() - timedelta(hours=8)).strftime('%Y-%m-%dT%H:%M:%SZ'),
                'content': 'After months of planning and public consultation, the city council has...'
            }
        ]
    
    def format_article_for_display(self, article: Dict[str, Any]) -> str:
        """Format article for display in the app"""
        title = article.get('title', 'No Title')
        description = article.get('description', '')
        source = article.get('source', 'Unknown Source')
        published_at = article.get('published_at', '')
        
        # Format date
        try:
            if published_at:
                date_obj = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                formatted_date = date_obj.strftime('%B %d, %Y at %I:%M %p')
            else:
                formatted_date = "Unknown date"
        except:
            formatted_date = "Unknown date"
        
        formatted_text = f"""
{title}

{description}

Source: {source}
Published: {formatted_date}
        """.strip()
        
        return formatted_text
