#!/usr/bin/env python3
"""
Simple test script for Fake News Detector components
Run this to verify all modules are working correctly
"""

import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing module imports...")
    
    try:
        from utils.preprocessing import TextPreprocessor
        print("✅ TextPreprocessor imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import TextPreprocessor: {e}")
        return False
    
    try:
        from utils.model_utils import FakeNewsDetector
        print("✅ FakeNewsDetector imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import FakeNewsDetector: {e}")
        return False
    
    try:
        from utils.visualizations import Visualizations
        print("✅ Visualizations imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import Visualizations: {e}")
        return False
    
    try:
        from utils.user_history import UserHistoryManager
        print("✅ UserHistoryManager imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import UserHistoryManager: {e}")
        return False
    
    try:
        from utils.news_api import NewsAPI
        print("✅ NewsAPI imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import NewsAPI: {e}")
        return False
    
    return True

def test_text_preprocessing():
    """Test text preprocessing functionality"""
    print("\n🔍 Testing text preprocessing...")
    
    try:
        from utils.preprocessing import TextPreprocessor
        preprocessor = TextPreprocessor()
        
        # Test text cleaning
        test_text = "   This is a test   text with   extra   spaces!   "
        cleaned = preprocessor.clean_text(test_text)
        print(f"✅ Text cleaning: '{cleaned}'")
        
        # Test language detection
        language = preprocessor.detect_language("This is English text")
        print(f"✅ Language detection: {language}")
        
        # Test preprocessing for model
        processed = preprocessor.preprocess_for_model("This is a TEST text with PUNCTUATION!")
        print(f"✅ Model preprocessing: '{processed}'")
        
        return True
        
    except Exception as e:
        print(f"❌ Text preprocessing test failed: {e}")
        return False

def test_fake_news_detection():
    """Test fake news detection functionality"""
    print("\n🔍 Testing fake news detection...")
    
    try:
        from utils.model_utils import FakeNewsDetector
        detector = FakeNewsDetector()
        
        # Test model info
        model_info = detector.get_model_info()
        print(f"✅ Model info: {model_info}")
        
        # Test prediction
        test_text = "This is a normal news article about local events"
        prediction, confidence = detector.predict(test_text)
        print(f"✅ Prediction: {prediction}, Confidence: {confidence}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Fake news detection test failed: {e}")
        return False

def test_visualizations():
    """Test visualization functionality"""
    print("\n🔍 Testing visualizations...")
    
    try:
        from utils.visualizations import Visualizations
        viz = Visualizations()
        
        # Test gauge chart creation
        gauge = viz.create_prediction_gauge("REAL", 85.5)
        print("✅ Gauge chart created successfully")
        
        # Test sentiment analysis
        sentiment = viz.create_sentiment_analysis("This is a positive and happy text")
        print("✅ Sentiment analysis chart created successfully")
        
        # Test word cloud
        wordcloud = viz.create_word_cloud("This is a test text for word cloud generation")
        print("✅ Word cloud created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Visualizations test failed: {e}")
        return False

def test_user_history():
    """Test user history management"""
    print("\n🔍 Testing user history management...")
    
    try:
        from utils.user_history import UserHistoryManager
        history_manager = UserHistoryManager()
        
        # Test adding prediction
        history_manager.add_prediction(
            username="test_user",
            article_title="Test Article",
            article_text="This is a test article content",
            language="en",
            prediction="REAL",
            confidence=85.0,
            sentiment="positive"
        )
        print("✅ Added test prediction successfully")
        
        # Test getting user stats
        stats = history_manager.get_user_stats("test_user")
        print(f"✅ User stats: {stats}")
        
        # Clean up test data
        history_manager.clear_user_history("test_user")
        print("✅ Test data cleaned up")
        
        return True
        
    except Exception as e:
        print(f"❌ User history test failed: {e}")
        return False

def test_news_api():
    """Test news API functionality"""
    print("\n🔍 Testing news API...")
    
    try:
        from utils.news_api import NewsAPI
        news_api = NewsAPI()
        
        # Test getting categories
        categories = news_api.get_news_categories()
        print(f"✅ News categories: {categories}")
        
        # Test getting countries
        countries = news_api.get_available_countries()
        print(f"✅ Available countries: {countries}")
        
        # Test getting sample headlines
        headlines = news_api.get_top_headlines()
        print(f"✅ Sample headlines retrieved: {len(headlines)} articles")
        
        return True
        
    except Exception as e:
        print(f"❌ News API test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Fake News Detector Component Tests...\n")
    
    tests = [
        test_imports,
        test_text_preprocessing,
        test_fake_news_detection,
        test_visualizations,
        test_user_history,
        test_news_api
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("📊 Test Results:")
    print(f"✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 All tests passed! The app is ready to run.")
        print("\nTo start the app, run:")
        print("streamlit run app.py")
    else:
        print("\n⚠️ Some tests failed. Please check the errors above.")
        print("Make sure all dependencies are installed:")
        print("pip install -r requirements.txt")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
