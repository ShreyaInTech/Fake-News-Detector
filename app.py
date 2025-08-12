import streamlit as st
import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader
import pandas as pd
from datetime import datetime
import os

# Import our custom modules
from utils.preprocessing import TextPreprocessor
from utils.model_utils import FakeNewsDetector
from utils.visualizations import Visualizations
from utils.user_history import UserHistoryManager
from utils.news_api import NewsAPI

# Page configuration
st.set_page_config(
    page_title="Fake News Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .prediction-box {
        padding: 2rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .fake-news {
        background-color: #ffebee;
        border: 2px solid #f44336;
    }
    .real-news {
        background-color: #e8f5e8;
        border: 2px solid #4caf50;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        margin: 0.5rem;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'username' not in st.session_state:
    st.session_state.username = None
if 'current_prediction' not in st.session_state:
    st.session_state.current_prediction = None

# Load authentication configuration
@st.cache_resource
def load_auth_config():
    try:
        with open('auth_config.yaml') as file:
            config = yaml.load(file, Loader=SafeLoader)
        return config
    except Exception as e:
        st.error(f"Failed to load authentication config: {str(e)}")
        return None

# Initialize components
@st.cache_resource
def initialize_components():
    """Initialize all app components"""
    preprocessor = TextPreprocessor()
    detector = FakeNewsDetector()
    visualizer = Visualizations()
    history_manager = UserHistoryManager()
    news_api = NewsAPI()
    return preprocessor, detector, visualizer, history_manager, news_api

# Authentication
def authenticate_user():
    """Handle user authentication"""
    config = load_auth_config()
    if not config:
        st.error("Authentication configuration not available")
        return False, None
    
    authenticator = stauth.Authenticate(
        config['credentials'],
        config['cookie']['name'],
        config['cookie']['key'],
        config['cookie']['expiry_days'],
        config['preauthorized']
    )
    
    name, authentication_status, username = authenticator.login('Login', 'main')
    
    if authentication_status == False:
        st.error('Username/password is incorrect')
        return False, None
    elif authentication_status == None:
        st.warning('Please enter your username and password')
        return False, None
    elif authentication_status:
        st.session_state.authenticated = True
        st.session_state.username = username
        return True, username
    
    return False, None

# Main app function
def main_app():
    """Main application after authentication"""
    preprocessor, detector, visualizer, history_manager, news_api = initialize_components()
    
    # Sidebar navigation
    st.sidebar.title("🔍 Fake News Detector")
    st.sidebar.markdown(f"**Welcome, {st.session_state.username}!**")
    
    # Navigation
    page = st.sidebar.selectbox(
        "Choose a page:",
        ["🏠 Home", "🔍 Fake News Detector", "📊 Dashboard", "📰 Latest News", "📈 My History", "⚙️ Settings"]
    )
    
    # Logout button
    if st.sidebar.button("Logout"):
        st.session_state.authenticated = False
        st.session_state.username = None
        st.rerun()
    
    # Page routing
    if page == "🏠 Home":
        show_home_page(detector, visualizer)
    elif page == "🔍 Fake News Detector":
        show_detector_page(preprocessor, detector, visualizer, history_manager)
    elif page == "📊 Dashboard":
        show_dashboard_page(visualizer, history_manager, detector)
    elif page == "📰 Latest News":
        show_news_page(news_api, preprocessor, detector, visualizer, history_manager)
    elif page == "📈 My History":
        show_history_page(history_manager, visualizer)
    elif page == "⚙️ Settings":
        show_settings_page(history_manager)

def show_home_page(detector, visualizer):
    """Display the home page with introduction and instructions"""
    st.markdown('<h1 class="main-header">🔍 Fake News Detector</h1>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ## Welcome to the Multi-user Fake News Detection Platform!
        
        This application uses advanced Natural Language Processing (NLP) and Machine Learning 
        techniques to help you identify potentially fake or misleading news articles.
        
        ### 🚀 Key Features:
        - **Multi-language Support**: Analyze news in various languages
        - **AI-Powered Detection**: Uses TF-IDF and Passive Aggressive Classifier
        - **Real-time Analysis**: Get instant results with confidence scores
        - **URL Support**: Analyze articles directly from web links
        - **Personal Dashboard**: Track your analysis history and statistics
        - **Latest News Integration**: Test articles from current headlines
        
        ### 🔧 How It Works:
        1. **Input**: Paste text or provide a URL
        2. **Processing**: Language detection and translation (if needed)
        3. **Analysis**: ML model analyzes content patterns
        4. **Results**: Get prediction with confidence score
        5. **Insights**: View sentiment analysis and key terms
        """)
    
    with col2:
        # Model information
        model_info = detector.get_model_info()
        st.info(f"""
        **Model Status**: {model_info['status']}
        
        **Type**: {model_info['type']}
        
        **Description**: {model_info['description']}
        """)
        
        # Quick stats
        st.metric("Model Ready", "✅ Active")
        st.metric("Languages Supported", "🌍 Multiple")
        st.metric("Analysis Speed", "⚡ Fast")
    
    st.markdown("---")
    
    # Getting started section
    st.markdown("### 🎯 Getting Started:")
    st.markdown("""
    1. **Navigate to 'Fake News Detector'** in the sidebar
    2. **Choose input method**: Text or URL
    3. **Submit your article** for analysis
    4. **Review results** and confidence scores
    5. **Explore your dashboard** for insights
    """)
    
    # Safety notice
    st.warning("""
    ⚠️ **Important Notice**: This tool is designed to assist in identifying potentially misleading content. 
    Always verify information from multiple reliable sources and use critical thinking skills. 
    The predictions are based on pattern analysis and should not be considered definitive proof.
    """)

def show_detector_page(preprocessor, detector, visualizer, history_manager):
    """Display the main fake news detection interface"""
    st.title("🔍 Fake News Detector")
    st.markdown("Analyze news articles for potential misinformation")
    
    # Input method selection
    input_method = st.radio(
        "Choose input method:",
        ["📝 Paste Article Text", "🔗 Article URL", "📰 Select from Latest News"]
    )
    
    article_text = ""
    article_title = ""
    source_language = "en"
    
    if input_method == "📝 Paste Article Text":
        article_text = st.text_area(
            "Paste your article text here:",
            height=200,
            placeholder="Enter the news article content to analyze..."
        )
        article_title = st.text_input("Article Title (optional):", placeholder="Enter article title...")
        
    elif input_method == "🔗 Article URL":
        url = st.text_input("Enter article URL:", placeholder="https://example.com/article...")
        if url:
            with st.spinner("Extracting article content..."):
                extracted_text, extracted_title = preprocessor.extract_text_from_url(url)
                if extracted_text:
                    article_text = extracted_text
                    article_title = extracted_title or "Extracted from URL"
                    st.success("Article content extracted successfully!")
                else:
                    st.error("Failed to extract content from URL. Please try a different URL or paste the text directly.")
        
    elif input_method == "📰 Select from Latest News":
        st.info("Go to 'Latest News' page to select articles for analysis.")
        return
    
    # Analysis section
    if article_text and len(article_text.strip()) > 10:
        st.markdown("---")
        st.subheader("📊 Analysis Results")
        
        # Language detection and translation
        source_language = preprocessor.detect_language(article_text)
        st.info(f"🌍 Detected language: {source_language.upper()}")
        
        if source_language != "en" and source_language != "unknown":
            with st.spinner("Translating to English..."):
                original_text, translated_text = preprocessor.translate_to_english(article_text, source_language)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("Original Text")
                    st.text_area("Original", original_text, height=150, disabled=True)
                
                with col2:
                    st.subheader("Translated Text (English)")
                    st.text_area("Translated", translated_text, height=150, disabled=True)
                
                # Use translated text for analysis
                analysis_text = translated_text
        else:
            analysis_text = article_text
        
        # Preprocess text for model
        processed_text = preprocessor.preprocess_for_model(analysis_text)
        
        # Run prediction
        with st.spinner("Analyzing article..."):
            prediction, confidence = detector.predict(processed_text)
            
            # Store current prediction in session state
            st.session_state.current_prediction = {
                'prediction': prediction,
                'confidence': confidence,
                'article_title': article_title,
                'article_text': article_text,
                'language': source_language
            }
        
        # Display results
        st.markdown("### 🎯 Prediction Results")
        
        # Create prediction display
        if prediction == "FAKE":
            prediction_class = "fake-news"
            prediction_icon = "🚨"
        else:
            prediction_class = "real-news"
            prediction_icon = "✅"
        
        st.markdown(f"""
        <div class="prediction-box {prediction_class}">
            <h2>{prediction_icon} Prediction: {prediction}</h2>
            <h3>Confidence: {confidence}%</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Confidence gauge
        st.plotly_chart(visualizer.create_prediction_gauge(prediction, confidence), use_container_width=True)
        
        # Sentiment analysis
        st.markdown("### 😊 Sentiment Analysis")
        sentiment_chart = visualizer.create_sentiment_analysis(analysis_text)
        st.plotly_chart(sentiment_chart, use_container_width=True)
        
        # Word cloud
        st.markdown("### 📝 Key Terms")
        wordcloud_chart = visualizer.create_word_cloud(analysis_text, "Article Word Cloud")
        st.plotly_chart(wordcloud_chart, use_container_width=True)
        
        # Save to history button
        if st.button("💾 Save to My History"):
            # Get sentiment
            sentiment_scores = visualizer.sentiment_analyzer.polarity_scores(analysis_text)
            sentiment = "positive" if sentiment_scores['pos'] > sentiment_scores['neg'] else "negative" if sentiment_scores['neg'] > sentiment_scores['pos'] else "neutral"
            
            history_manager.add_prediction(
                username=st.session_state.username,
                article_title=article_title or "Untitled Article",
                article_text=article_text,
                language=source_language,
                prediction=prediction,
                confidence=confidence,
                sentiment=sentiment
            )
            st.success("Analysis saved to your history!")
            
    elif article_text and len(article_text.strip()) <= 10:
        st.warning("Please enter a longer article text for analysis (minimum 10 characters).")

def show_dashboard_page(visualizer, history_manager, detector):
    """Display the analytics dashboard"""
    st.title("📊 Analytics Dashboard")
    
    # Get statistics
    user_stats = history_manager.get_user_stats(st.session_state.username)
    global_stats = history_manager.get_global_stats()
    
    # User statistics
    st.subheader("👤 Your Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Predictions", user_stats.get('total_predictions', 0))
    with col2:
        st.metric("Fake News Detected", user_stats.get('fake_count', 0))
    with col3:
        st.metric("Real News Confirmed", user_stats.get('real_count', 0))
    with col4:
        st.metric("Avg Confidence", f"{user_stats.get('avg_confidence', 0)}%")
    
    # Global statistics
    st.subheader("🌍 Global Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Predictions", global_stats.get('total_predictions', 0))
    with col2:
        st.metric("Total Users", global_stats.get('total_users', 0))
    with col3:
        st.metric("Fake News %", f"{global_stats.get('fake_percentage', 0)}%")
    with col4:
        st.metric("Real News %", f"{global_stats.get('real_percentage', 0)}%")
    
    # Charts
    st.markdown("---")
    
    # Model performance
    st.subheader("🤖 Model Performance")
    model_info = detector.get_model_info()
    performance_chart = visualizer.create_model_performance_chart(model_info)
    st.plotly_chart(performance_chart, use_container_width=True)
    
    # Confidence distribution
    st.subheader("📈 Confidence Distribution")
    confidence_scores = history_manager.get_confidence_distribution()
    confidence_chart = visualizer.create_confidence_distribution(confidence_scores)
    st.plotly_chart(confidence_chart, use_container_width=True)
    
    # Language distribution
    st.subheader("🌍 Language Distribution")
    language_dist = history_manager.get_language_distribution()
    if language_dist:
        languages = list(language_dist.keys())
        counts = list(language_dist.values())
        language_chart = visualizer.create_language_distribution(languages)
        st.plotly_chart(language_chart, use_container_width=True)
    else:
        st.info("No language data available yet. Start analyzing articles to see language distribution.")
    
    # Recent predictions
    if user_stats.get('recent_predictions'):
        st.subheader("🕒 Recent Predictions")
        recent_df = pd.DataFrame(user_stats['recent_predictions'])
        st.dataframe(recent_df[['timestamp', 'article_title', 'prediction', 'confidence']], use_container_width=True)

def show_news_page(news_api, preprocessor, detector, visualizer, history_manager):
    """Display latest news and allow selection for analysis"""
    st.title("📰 Latest News")
    st.markdown("Select articles from latest headlines to analyze")
    
    # News filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        country = st.selectbox("Country", news_api.get_available_countries(), index=0)
    
    with col2:
        category = st.selectbox("Category", news_api.get_news_categories(), index=0)
    
    with col3:
        page_size = st.selectbox("Number of Articles", [5, 10, 15, 20], index=1)
    
    # Fetch news
    if st.button("🔄 Refresh News"):
        st.rerun()
    
    # Get headlines
    with st.spinner("Fetching latest news..."):
        articles = news_api.get_top_headlines(country, category, page_size)
    
    if articles:
        st.success(f"Found {len(articles)} articles")
        
        # Display articles
        for i, article in enumerate(articles):
            with st.expander(f"📰 {article['title']}", expanded=False):
                st.markdown(f"**Source:** {article['source']}")
                st.markdown(f"**Published:** {article['published_at']}")
                st.markdown(f"**Description:** {article['description']}")
                
                # Format article for analysis
                formatted_text = news_api.format_article_for_display(article)
                
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.text_area("Article Content", formatted_text, height=150, disabled=True, key=f"article_{i}")
                
                with col2:
                    if st.button(f"🔍 Analyze Article {i+1}", key=f"analyze_{i}"):
                        # Run analysis
                        analysis_text = formatted_text
                        processed_text = preprocessor.preprocess_for_model(analysis_text)
                        
                        with st.spinner("Analyzing..."):
                            prediction, confidence = detector.predict(processed_text)
                            
                            # Display results
                            if prediction == "FAKE":
                                st.error(f"🚨 Prediction: {prediction}")
                            else:
                                st.success(f"✅ Prediction: {prediction}")
                            
                            st.metric("Confidence", f"{confidence}%")
                            
                            # Save to history
                            if st.button(f"💾 Save Result {i+1}", key=f"save_{i}"):
                                sentiment_scores = visualizer.sentiment_analyzer.polarity_scores(analysis_text)
                                sentiment = "positive" if sentiment_scores['pos'] > sentiment_scores['neg'] else "negative" if sentiment_scores['neg'] > sentiment_scores['pos'] else "neutral"
                                
                                history_manager.add_prediction(
                                    username=st.session_state.username,
                                    article_title=article['title'],
                                    article_text=formatted_text,
                                    language="en",  # Assuming English for news API
                                    prediction=prediction,
                                    confidence=confidence,
                                    sentiment=sentiment
                                )
                                st.success("Saved to history!")
    else:
        st.warning("No articles found. Please try different filters or check your internet connection.")

def show_history_page(history_manager, visualizer):
    """Display user's prediction history"""
    st.title("📈 My History")
    st.markdown("View and manage your analysis history")
    
    # Get user history
    user_history = history_manager.get_user_history(st.session_state.username)
    
    if not user_history.empty:
        # History statistics
        st.subheader("📊 History Overview")
        user_stats = history_manager.get_user_stats(st.session_state.username)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Analyses", user_stats['total_predictions'])
        with col2:
            st.metric("Fake Detected", user_stats['fake_count'])
        with col3:
            st.metric("Real Confirmed", user_stats['real_count'])
        with col4:
            st.metric("Avg Confidence", f"{user_stats['avg_confidence']}%")
        
        # History chart
        st.subheader("📈 Analysis Trends")
        history_chart = visualizer.create_prediction_history_chart(user_stats['recent_predictions'])
        st.plotly_chart(history_chart, use_container_width=True)
        
        # Detailed history table
        st.subheader("📋 Detailed History")
        
        # Filter options
        col1, col2, col3 = st.columns(3)
        with col1:
            prediction_filter = st.selectbox("Filter by Prediction", ["All", "FAKE", "REAL"])
        with col2:
            language_filter = st.selectbox("Filter by Language", ["All"] + user_stats['languages_used'])
        with col3:
            date_filter = st.date_input("Filter by Date", value=None)
        
        # Apply filters
        filtered_history = user_history.copy()
        
        if prediction_filter != "All":
            filtered_history = filtered_history[filtered_history['prediction'] == prediction_filter]
        
        if language_filter != "All":
            filtered_history = filtered_history[filtered_history['language'] == language_filter]
        
        if date_filter:
            filtered_history = filtered_history[
                pd.to_datetime(filtered_history['timestamp']).dt.date == date_filter
            ]
        
        # Display filtered results
        if not filtered_history.empty:
            st.dataframe(
                filtered_history[['timestamp', 'article_title', 'language', 'prediction', 'confidence', 'sentiment']],
                use_container_width=True
            )
            
            # Export options
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📥 Export to CSV"):
                    csv_data = history_manager.export_user_history(st.session_state.username)
                    if csv_data:
                        st.download_button(
                            label="Download CSV",
                            data=csv_data,
                            file_name=f"fake_news_history_{st.session_state.username}_{datetime.now().strftime('%Y%m%d')}.csv",
                            mime="text/csv"
                        )
            
            with col2:
                if st.button("🗑️ Clear History"):
                    if st.checkbox("I confirm I want to delete all my history"):
                        history_manager.clear_user_history(st.session_state.username)
                        st.rerun()
        else:
            st.info("No results match the selected filters.")
            
    else:
        st.info("No analysis history found. Start analyzing articles to build your history!")
        
        # Quick start guide
        st.markdown("### 🚀 Quick Start:")
        st.markdown("""
        1. Go to **Fake News Detector** page
        2. Paste an article or provide a URL
        3. Get instant analysis results
        4. Save results to build your history
        """)

def show_settings_page(history_manager):
    """Display user settings and account management"""
    st.title("⚙️ Settings")
    st.markdown("Manage your account and preferences")
    
    # User information
    st.subheader("👤 Account Information")
    st.info(f"**Username:** {st.session_state.username}")
    st.info(f"**Account Type:** Standard User")
    st.info(f"**Member Since:** {datetime.now().strftime('%B %Y')}")
    
    # Data management
    st.subheader("📊 Data Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📥 Export All Data"):
            csv_data = history_manager.export_user_history(st.session_state.username)
            if csv_data:
                st.download_button(
                    label="Download Complete History",
                    data=csv_data,
                    file_name=f"complete_history_{st.session_state.username}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
    
    with col2:
        if st.button("🗑️ Clear All Data"):
            st.warning("⚠️ This action cannot be undone!")
            if st.checkbox("I understand this will permanently delete all my data"):
                history_manager.clear_user_history(st.session_state.username)
                st.success("All data cleared successfully!")
                st.rerun()
    
    # App information
    st.subheader("ℹ️ Application Information")
    st.markdown("""
    **Version:** 1.0.0  
    **Last Updated:** January 2024  
    **Model:** TF-IDF + Passive Aggressive Classifier  
    **Languages Supported:** Multiple (with translation)  
    **Data Storage:** Local CSV files  
    """)
    
    # Support and feedback
    st.subheader("💬 Support & Feedback")
    st.markdown("""
    If you encounter any issues or have suggestions for improvement:
    
    - **Report Bugs:** Use the issue tracker in the repository
    - **Feature Requests:** Submit through the project page
    - **Documentation:** Check the README file for detailed instructions
    """)
    
    # Privacy notice
    st.subheader("🔒 Privacy & Security")
    st.info("""
    **Data Privacy:** Your analysis history is stored locally and is not shared with third parties.
    
    **Security:** All passwords are securely hashed using bcrypt encryption.
    
    **Data Retention:** Your data is stored indefinitely unless manually deleted.
    """)

# Main app execution
def main():
    """Main application entry point"""
    # Check if user is authenticated
    if not st.session_state.authenticated:
        success, username = authenticate_user()
        if not success:
            return
        else:
            st.rerun()
    
    # User is authenticated, show main app
    main_app()

if __name__ == "__main__":
    main()
