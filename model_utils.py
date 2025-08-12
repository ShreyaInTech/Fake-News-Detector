import pickle
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import PassiveAggressiveClassifier
from sklearn.pipeline import Pipeline
from transformers import pipeline
import torch
import streamlit as st
from typing import Tuple, Dict, Any
import os

class FakeNewsDetector:
    """Handles fake news detection using ML models"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.model_type = "tfidf"  # Default to TF-IDF
        self.load_model()
    
    @st.cache_resource
    def load_model(_self):
        """Load the ML model (cached for performance)"""
        try:
            # Try to load pre-trained model
            if os.path.exists("fake_news_model/model.pkl"):
                with open("fake_news_model/model.pkl", "rb") as f:
                    _self.model = pickle.load(f)
                _self.model_type = "tfidf"
                st.success("Loaded pre-trained TF-IDF model")
            else:
                # Create and train a new model
                _self.create_and_train_model()
                
        except Exception as e:
            st.error(f"Failed to load model: {str(e)}")
            _self.create_and_train_model()
    
    def create_and_train_model(self):
        """Create and train a new TF-IDF + PassiveAggressive model"""
        try:
            # Create synthetic training data (in production, use real dataset)
            fake_texts = [
                "breaking news aliens discovered on mars scientists confirm",
                "miracle cure found for all diseases doctors shocked",
                "government hiding secret technology from public",
                "celebrity spotted with mysterious creature",
                "ancient civilization discovered in backyard",
                "time travel breakthrough announced by scientists",
                "dragon found living in local forest",
                "vampires confirmed to exist in modern society",
                "unicorn spotted in central park",
                "bigfoot captured on camera in suburban neighborhood"
            ]
            
            real_texts = [
                "new study shows benefits of exercise on mental health",
                "scientists discover new species of butterfly in amazon",
                "local restaurant wins award for best cuisine",
                "weather forecast predicts rain for weekend",
                "school district announces new educational program",
                "company reports quarterly earnings growth",
                "city council approves new park construction",
                "researchers find link between diet and longevity",
                "local artist opens new gallery downtown",
                "hospital introduces new medical technology"
            ]
            
            # Create training data
            texts = fake_texts + real_texts
            labels = [1] * len(fake_texts) + [0] * len(real_texts)  # 1 for fake, 0 for real
            
            # Create and train pipeline
            vectorizer = TfidfVectorizer(max_features=5000, stop_words='english')
            classifier = PassiveAggressiveClassifier(max_iter=100, random_state=42)
            
            self.model = Pipeline([
                ('tfidf', vectorizer),
                ('classifier', classifier)
            ])
            
            # Train the model
            self.model.fit(texts, labels)
            self.model_type = "tfidf"
            
            # Save the model
            os.makedirs("fake_news_model", exist_ok=True)
            with open("fake_news_model/model.pkl", "wb") as f:
                pickle.dump(self.model, f)
                
            st.success("Created and trained new TF-IDF model")
            
        except Exception as e:
            st.error(f"Failed to create model: {str(e)}")
            # Fallback to simple rule-based detection
            self.model = None
            self.model_type = "rule_based"
    
    def predict(self, text: str) -> Tuple[str, float]:
        """Predict if text is fake news"""
        try:
            if not text or len(text.strip()) < 10:
                return "Invalid input", 0.0
            
            if self.model_type == "tfidf" and self.model:
                # Use ML model
                prediction = self.model.predict([text])[0]
                confidence = self.get_confidence(text)
                
                result = "FAKE" if prediction == 1 else "REAL"
                return result, confidence
                
            elif self.model_type == "rule_based":
                # Fallback to rule-based detection
                return self.rule_based_detection(text)
            else:
                return "Model not available", 0.0
                
        except Exception as e:
            st.error(f"Prediction failed: {str(e)}")
            return "Error", 0.0
    
    def get_confidence(self, text: str) -> float:
        """Get confidence score for prediction"""
        try:
            if self.model_type == "tfidf" and self.model:
                # Get prediction probabilities
                proba = self.model.predict_proba([text])[0]
                confidence = max(proba) * 100
                return round(confidence, 2)
            else:
                return 75.0  # Default confidence for rule-based
        except:
            return 75.0
    
    def rule_based_detection(self, text: str) -> Tuple[str, float]:
        """Simple rule-based fake news detection"""
        text_lower = text.lower()
        
        # Suspicious keywords that might indicate fake news
        suspicious_words = [
            'shocking', 'amazing', 'incredible', 'unbelievable', 'miracle',
            'secret', 'hidden', 'conspiracy', 'cover-up', 'exposed',
            'breaking', 'urgent', 'exclusive', 'insider', 'leaked',
            'scientists shocked', 'doctors baffled', 'experts stunned'
        ]
        
        # Count suspicious words
        suspicious_count = sum(1 for word in suspicious_words if word in text_lower)
        
        # Calculate confidence based on suspicious word count
        if suspicious_count == 0:
            confidence = 85.0
        elif suspicious_count <= 2:
            confidence = 70.0
        else:
            confidence = 60.0
        
        # Determine if fake based on suspicious words and text length
        is_fake = suspicious_count > 1 or len(text) < 100
        
        result = "FAKE" if is_fake else "REAL"
        return result, confidence
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        return {
            "type": self.model_type,
            "status": "loaded" if self.model else "not available",
            "description": "TF-IDF + PassiveAggressive Classifier" if self.model_type == "tfidf" else "Rule-based detection"
        }
