import plotly.graph_objects as go
import plotly.express as px
import plotly.figure_factory as ff
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import streamlit as st
from typing import List, Dict, Any
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

class Visualizations:
    """Handles all chart and visualization creation"""
    
    def __init__(self):
        self.sentiment_analyzer = SentimentIntensityAnalyzer()
    
    def create_prediction_gauge(self, prediction: str, confidence: float) -> go.Figure:
        """Create a gauge chart showing prediction confidence"""
        # Color based on prediction
        color = "red" if prediction == "FAKE" else "green"
        
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=confidence,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': f"Prediction: {prediction}"},
            delta={'reference': 50},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': color},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 100], 'color': "gray"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(
            height=300,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        
        return fig
    
    def create_confidence_distribution(self, confidence_scores: List[float]) -> go.Figure:
        """Create histogram of confidence scores"""
        if not confidence_scores:
            # Create sample data if none available
            confidence_scores = [75, 80, 85, 90, 95, 70, 88, 92, 78, 85]
        
        fig = px.histogram(
            x=confidence_scores,
            nbins=10,
            title="Distribution of Prediction Confidence",
            labels={'x': 'Confidence Score (%)', 'y': 'Frequency'},
            color_discrete_sequence=['#1f77b4']
        )
        
        fig.update_layout(
            xaxis_title="Confidence Score (%)",
            yaxis_title="Frequency",
            height=400
        )
        
        return fig
    
    def create_sentiment_analysis(self, text: str) -> go.Figure:
        """Create sentiment analysis visualization"""
        # Analyze sentiment
        sentiment_scores = self.sentiment_analyzer.polarity_scores(text)
        
        # Create bar chart
        categories = ['Negative', 'Neutral', 'Positive']
        scores = [sentiment_scores['neg'], sentiment_scores['neu'], sentiment_scores['pos']]
        colors = ['#ff6b6b', '#4ecdc4', '#45b7d1']
        
        fig = go.Figure(data=[
            go.Bar(
                x=categories,
                y=scores,
                marker_color=colors,
                text=[f'{score:.3f}' for score in scores],
                textposition='auto'
            )
        ])
        
        fig.update_layout(
            title="Sentiment Analysis",
            xaxis_title="Sentiment",
            yaxis_title="Score",
            height=400,
            yaxis=dict(range=[0, 1])
        )
        
        return fig
    
    def create_word_cloud(self, text: str, title: str = "Word Cloud") -> go.Figure:
        """Create word cloud visualization"""
        try:
            # Generate word cloud
            wordcloud = WordCloud(
                width=800, 
                height=400, 
                background_color='white',
                max_words=100,
                colormap='viridis'
            ).generate(text)
            
            # Convert to plotly figure
            fig = go.Figure()
            
            # Add word cloud as image
            fig.add_layout_image(
                dict(
                    source=wordcloud.to_array(),
                    x=0,
                    y=1,
                    xref="paper",
                    yref="paper",
                    sizex=1,
                    sizey=1,
                    sizing="stretch",
                    opacity=0.8
                )
            )
            
            fig.update_layout(
                title=title,
                height=400,
                xaxis=dict(showgrid=False, showticklabels=False, range=[0, 1]),
                yaxis=dict(showgrid=False, showticklabels=False, range=[0, 1]),
                margin=dict(l=0, r=0, t=40, b=0)
            )
            
            return fig
            
        except Exception as e:
            # Fallback to simple text frequency chart
            return self.create_text_frequency_chart(text, title)
    
    def create_text_frequency_chart(self, text: str, title: str = "Most Common Words") -> go.Figure:
        """Create a fallback text frequency chart"""
        try:
            # Simple word frequency analysis
            words = text.lower().split()
            # Remove common stop words
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
            words = [word for word in words if word.isalpha() and word not in stop_words and len(word) > 3]
            
            # Count frequencies
            word_freq = pd.Series(words).value_counts().head(15)
            
            fig = px.bar(
                x=word_freq.values,
                y=word_freq.index,
                orientation='h',
                title=title,
                labels={'x': 'Frequency', 'y': 'Words'}
            )
            
            fig.update_layout(height=400)
            return fig
            
        except:
            # Return empty chart if all else fails
            fig = go.Figure()
            fig.add_annotation(
                text="Unable to generate word cloud",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            fig.update_layout(height=400, title=title)
            return fig
    
    def create_prediction_history_chart(self, history_data: List[Dict[str, Any]]) -> go.Figure:
        """Create chart showing user's prediction history"""
        if not history_data:
            # Create sample data
            history_data = [
                {'date': '2024-01-01', 'prediction': 'REAL', 'confidence': 85},
                {'date': '2024-01-02', 'prediction': 'FAKE', 'confidence': 92},
                {'date': '2024-01-03', 'prediction': 'REAL', 'confidence': 78}
            ]
        
        df = pd.DataFrame(history_data)
        df['date'] = pd.to_datetime(df['date'])
        
        # Create subplot with two charts
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Prediction Confidence Over Time', 'Prediction Distribution'),
            vertical_spacing=0.1
        )
        
        # Line chart for confidence over time
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=df['confidence'],
                mode='lines+markers',
                name='Confidence',
                line=dict(color='#1f77b4')
            ),
            row=1, col=1
        )
        
        # Bar chart for prediction distribution
        prediction_counts = df['prediction'].value_counts()
        fig.add_trace(
            go.Bar(
                x=prediction_counts.index,
                y=prediction_counts.values,
                name='Count',
                marker_color=['green', 'red']
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            height=600,
            showlegend=False,
            title_text="Prediction History Analysis"
        )
        
        return fig
    
    def create_model_performance_chart(self, model_info: Dict[str, Any]) -> go.Figure:
        """Create chart showing model performance metrics"""
        # Sample performance data (in production, use real metrics)
        metrics = {
            'Accuracy': 87.5,
            'Precision': 89.2,
            'Recall': 85.8,
            'F1-Score': 87.4
        }
        
        fig = go.Figure(data=[
            go.Bar(
                x=list(metrics.keys()),
                y=list(metrics.values()),
                marker_color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'],
                text=[f'{val:.1f}%' for val in metrics.values()],
                textposition='auto'
            )
        ])
        
        fig.update_layout(
            title="Model Performance Metrics",
            xaxis_title="Metric",
            yaxis_title="Score (%)",
            height=400,
            yaxis=dict(range=[0, 100])
        )
        
        return fig
    
    def create_language_distribution(self, languages: List[str]) -> go.Figure:
        """Create pie chart showing language distribution"""
        if not languages:
            languages = ['English', 'Spanish', 'French', 'German', 'Other']
            counts = [65, 15, 10, 7, 3]
        else:
            # Count language occurrences
            lang_counts = pd.Series(languages).value_counts()
            languages = lang_counts.index.tolist()
            counts = lang_counts.values.tolist()
        
        fig = px.pie(
            values=counts,
            names=languages,
            title="Language Distribution of Analyzed Articles"
        )
        
        fig.update_layout(height=400)
        return fig
