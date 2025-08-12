import pandas as pd
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
import streamlit as st

class UserHistoryManager:
    """Manages user prediction history and data storage"""
    
    def __init__(self):
        self.history_file = "data/user_history.csv"
        self.ensure_data_directory()
        self.load_history()
    
    def ensure_data_directory(self):
        """Ensure the data directory exists"""
        os.makedirs("data", exist_ok=True)
    
    def load_history(self):
        """Load existing user history from CSV"""
        try:
            if os.path.exists(self.history_file):
                self.history_df = pd.read_csv(self.history_file)
            else:
                # Create empty history dataframe
                self.history_df = pd.DataFrame(columns=[
                    'username', 'timestamp', 'article_title', 'article_text', 
                    'language', 'prediction', 'confidence', 'sentiment'
                ])
                self.save_history()
        except Exception as e:
            st.error(f"Failed to load user history: {str(e)}")
            self.history_df = pd.DataFrame(columns=[
                'username', 'timestamp', 'article_title', 'article_text', 
                'language', 'prediction', 'confidence', 'sentiment'
            ])
    
    def save_history(self):
        """Save user history to CSV"""
        try:
            self.history_df.to_csv(self.history_file, index=False)
        except Exception as e:
            st.error(f"Failed to save user history: {str(e)}")
    
    def add_prediction(self, username: str, article_title: str, article_text: str, 
                      language: str, prediction: str, confidence: float, sentiment: str = "neutral"):
        """Add a new prediction to user history"""
        try:
            new_record = {
                'username': username,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'article_title': article_title[:200],  # Limit title length
                'article_text': article_text[:500],    # Limit text length
                'language': language,
                'prediction': prediction,
                'confidence': confidence,
                'sentiment': sentiment
            }
            
            # Add to dataframe
            self.history_df = pd.concat([
                self.history_df, 
                pd.DataFrame([new_record])
            ], ignore_index=True)
            
            # Save to file
            self.save_history()
            
        except Exception as e:
            st.error(f"Failed to add prediction to history: {str(e)}")
    
    def get_user_history(self, username: str) -> pd.DataFrame:
        """Get prediction history for a specific user"""
        try:
            user_history = self.history_df[self.history_df['username'] == username].copy()
            user_history['timestamp'] = pd.to_datetime(user_history['timestamp'])
            return user_history.sort_values('timestamp', ascending=False)
        except Exception as e:
            st.error(f"Failed to get user history: {str(e)}")
            return pd.DataFrame()
    
    def get_user_stats(self, username: str) -> Dict[str, Any]:
        """Get statistics for a specific user"""
        try:
            user_history = self.get_user_history(username)
            
            if user_history.empty:
                return {
                    'total_predictions': 0,
                    'fake_count': 0,
                    'real_count': 0,
                    'avg_confidence': 0,
                    'languages_used': [],
                    'recent_predictions': []
                }
            
            stats = {
                'total_predictions': len(user_history),
                'fake_count': len(user_history[user_history['prediction'] == 'FAKE']),
                'real_count': len(user_history[user_history['prediction'] == 'REAL']),
                'avg_confidence': round(user_history['confidence'].mean(), 2),
                'languages_used': user_history['language'].unique().tolist(),
                'recent_predictions': user_history.head(5).to_dict('records')
            }
            
            return stats
            
        except Exception as e:
            st.error(f"Failed to get user stats: {str(e)}")
            return {}
    
    def get_global_stats(self) -> Dict[str, Any]:
        """Get global statistics across all users"""
        try:
            if self.history_df.empty:
                return {
                    'total_predictions': 0,
                    'total_users': 0,
                    'fake_percentage': 0,
                    'real_percentage': 0,
                    'avg_confidence': 0,
                    'languages_used': []
                }
            
            stats = {
                'total_predictions': len(self.history_df),
                'total_users': self.history_df['username'].nunique(),
                'fake_percentage': round(
                    len(self.history_df[self.history_df['prediction'] == 'FAKE']) / len(self.history_df) * 100, 2
                ),
                'real_percentage': round(
                    len(self.history_df[self.history_df['prediction'] == 'REAL']) / len(self.history_df) * 100, 2
                ),
                'avg_confidence': round(self.history_df['confidence'].mean(), 2),
                'languages_used': self.history_df['language'].value_counts().to_dict()
            }
            
            return stats
            
        except Exception as e:
            st.error(f"Failed to get global stats: {str(e)}")
            return {}
    
    def export_user_history(self, username: str) -> str:
        """Export user history to CSV string"""
        try:
            user_history = self.get_user_history(username)
            if user_history.empty:
                return ""
            
            # Convert to CSV string
            csv_string = user_history.to_csv(index=False)
            return csv_string
            
        except Exception as e:
            st.error(f"Failed to export user history: {str(e)}")
            return ""
    
    def clear_user_history(self, username: str):
        """Clear all history for a specific user"""
        try:
            self.history_df = self.history_df[self.history_df['username'] != username]
            self.save_history()
            st.success(f"History cleared for user: {username}")
        except Exception as e:
            st.error(f"Failed to clear user history: {str(e)}")
    
    def get_language_distribution(self) -> Dict[str, int]:
        """Get distribution of languages used"""
        try:
            if self.history_df.empty:
                return {}
            
            return self.history_df['language'].value_counts().to_dict()
        except Exception as e:
            st.error(f"Failed to get language distribution: {str(e)}")
            return {}
    
    def get_confidence_distribution(self) -> List[float]:
        """Get list of confidence scores for analysis"""
        try:
            if self.history_df.empty:
                return []
            
            return self.history_df['confidence'].tolist()
        except Exception as e:
            st.error(f"Failed to get confidence distribution: {str(e)}")
            return []
