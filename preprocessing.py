import re
import string
import requests
from typing import Tuple, Optional
from langdetect import detect, LangDetectException
from googletrans import Translator
from newspaper import Article
from bs4 import BeautifulSoup
import streamlit as st

class TextPreprocessor:
    """Handles text preprocessing, language detection, and translation"""
    
    def __init__(self):
        self.translator = Translator()
        
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)]', '', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def detect_language(self, text: str) -> str:
        """Detect the language of the input text"""
        try:
            if not text or len(text.strip()) < 10:
                return "unknown"
            return detect(text)
        except LangDetectException:
            return "unknown"
    
    def translate_to_english(self, text: str, source_lang: str) -> Tuple[str, str]:
        """Translate text to English and return both original and translated"""
        try:
            if source_lang == "en" or source_lang == "unknown":
                return text, text
            
            # Clean text before translation
            clean_text = self.clean_text(text)
            
            # Translate to English
            translation = self.translator.translate(clean_text, dest='en')
            translated_text = translation.text
            
            return clean_text, translated_text
            
        except Exception as e:
            st.warning(f"Translation failed: {str(e)}. Using original text.")
            return text, text
    
    def extract_text_from_url(self, url: str) -> Tuple[Optional[str], Optional[str]]:
        """Extract text content from a news article URL"""
        try:
            # Try newspaper3k first
            article = Article(url)
            article.download()
            article.parse()
            
            if article.text and len(article.text.strip()) > 100:
                return article.text, article.title
            
            # Fallback to BeautifulSoup
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text from common article containers
            article_text = ""
            article_title = ""
            
            # Try to find title
            title_tag = soup.find('title')
            if title_tag:
                article_title = title_tag.get_text().strip()
            
            # Try to find main content
            main_content = soup.find(['article', 'main', 'div'], 
                                   class_=re.compile(r'content|article|post|entry', re.I))
            
            if main_content:
                article_text = main_content.get_text()
            else:
                # Fallback: get all text from body
                body = soup.find('body')
                if body:
                    article_text = body.get_text()
            
            # Clean the extracted text
            if article_text:
                article_text = self.clean_text(article_text)
                return article_text, article_title
                
        except Exception as e:
            st.error(f"Failed to extract text from URL: {str(e)}")
        
        return None, None
    
    def preprocess_for_model(self, text: str) -> str:
        """Prepare text for the ML model"""
        # Clean text
        text = self.clean_text(text)
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove punctuation (keep spaces)
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
