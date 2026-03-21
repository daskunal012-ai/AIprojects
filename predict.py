"""
Prediction Module for Fake News Detection
Loads trained model and vectorizer for making predictions
"""

import os
import pickle
import numpy as np
from preprocess import TextPreprocessor


class FakeNewsPredictor:
    """
    Prediction engine for fake news detection
    Loads pre-trained model and vectorizer for inference
    """
    
    def __init__(self, model_path='model/model.pkl', vectorizer_path='model/vectorizer.pkl'):
        """
        Initialize predictor
        
        Args:
            model_path (str): Path to saved model
            vectorizer_path (str): Path to saved vectorizer
        """
        self.model = None
        self.vectorizer = None
        self.preprocessor = TextPreprocessor()
        
        self.load_model(model_path)
        self.load_vectorizer(vectorizer_path)
    
    def load_model(self, model_path):
        """
        Load trained model from disk
        
        Args:
            model_path (str): Path to model file
        """
        if not os.path.exists(model_path):
            print(f"❌ Model not found at {model_path}")
            print("Please run: python train_model.py")
            return False
        
        try:
            with open(model_path, 'rb') as f:
                self.model = pickle.load(f)
            print(f"✅ Model loaded from {model_path}")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
    
    def load_vectorizer(self, vectorizer_path):
        """
        Load TF-IDF vectorizer from disk
        
        Args:
            vectorizer_path (str): Path to vectorizer file
        """
        if not os.path.exists(vectorizer_path):
            print(f"❌ Vectorizer not found at {vectorizer_path}")
            print("Please run: python train_model.py")
            return False
        
        try:
            with open(vectorizer_path, 'rb') as f:
                self.vectorizer = pickle.load(f)
            print(f"✅ Vectorizer loaded from {vectorizer_path}")
            return True
        except Exception as e:
            print(f"❌ Error loading vectorizer: {e}")
            return False
    
    def preprocess_text(self, text):
        """
        Preprocess input text
        
        Args:
            text (str): Raw text to preprocess
            
        Returns:
            str: Cleaned text
        """
        return self.preprocessor.clean_text(text)
    
    def predict(self, text):
        """
        Predict if news is fake or real
        
        Args:
            text (str): News article text
            
        Returns:
            dict: Prediction result with label and probability
        """
        if self.model is None or self.vectorizer is None:
            return {
                'error': 'Model or vectorizer not loaded',
                'success': False
            }
        
        # Preprocess text
        cleaned_text = self.preprocess_text(text)
        
        if not cleaned_text or len(cleaned_text) < 5:
            return {
                'error': 'Text is too short or empty after preprocessing',
                'success': False
            }
        
        try:
            # Vectorize text
            text_vec = self.vectorizer.transform([cleaned_text])
            
            # Make prediction
            prediction = self.model.predict(text_vec)[0]
            confidence = max(self.model.predict_proba(text_vec)[0])
            
            # Map to label
            label = 'REAL NEWS' if prediction == 1 else 'FAKE NEWS'
            
            return {
                'success': True,
                'prediction': label,
                'confidence': float(confidence),
                'probability_fake': float(self.model.predict_proba(text_vec)[0][0]),
                'probability_real': float(self.model.predict_proba(text_vec)[0][1]),
                'cleaned_text': cleaned_text
            }
        
        except Exception as e:
            return {
                'error': f'Prediction error: {str(e)}',
                'success': False
            }
    
    def predict_batch(self, texts):
        """
        Make predictions for multiple texts
        
        Args:
            texts (list): List of text strings
            
        Returns:
            list: List of prediction results
        """
        results = []
        for text in texts:
            result = self.predict(text)
            results.append(result)
        return results


def predict_news(news_text, model_path='model/model.pkl', vectorizer_path='model/vectorizer.pkl'):
    """
    Standalone function to predict if news is fake or real
    
    Args:
        news_text (str): News article text
        model_path (str): Path to saved model
        vectorizer_path (str): Path to saved vectorizer
        
    Returns:
        dict: Prediction result
    """
    predictor = FakeNewsPredictor(model_path, vectorizer_path)
    return predictor.predict(news_text)


if __name__ == "__main__":
    # Test predictions
    print("=" * 60)
    print("FAKE NEWS DETECTION - PREDICTION TEST")
    print("=" * 60)
    
    predictor = FakeNewsPredictor()
    
    if predictor.model is None or predictor.vectorizer is None:
        print("\n❌ Models not loaded. Please train first with: python train_model.py")
    else:
        # Test examples
        test_articles = [
            """
            Breaking News: Scientists Discover Cure for Cancer Using Simple Kitchen Ingredients!
            Researchers claim that combining turmeric, ginger, and lemon juice can cure all types
            of cancer. This revolutionary discovery has not been verified by any medical organization.
            Share this with everyone you know!
            """,
            """
            New Study Shows Exercise Improves Mental Health
            A comprehensive meta-analysis of 150 studies published in JAMA Psychiatry found that
            regular physical activity significantly reduces symptoms of depression and anxiety.
            The research, conducted over 20 years, involved over 100,000 participants across
            multiple countries and healthcare systems.
            """
        ]
        
        for i, article in enumerate(test_articles, 1):
            print(f"\n{'='*60}")
            print(f"Test Article {i}:")
            print(f"{'='*60}")
            print(article[:150] + "...")
            
            result = predictor.predict(article)
            
            if result['success']:
                print(f"\n✅ Prediction: {result['prediction']}")
                print(f"Confidence: {result['confidence']:.4f}")
                print(f"Fake Probability: {result['probability_fake']:.4f}")
                print(f"Real Probability: {result['probability_real']:.4f}")
            else:
                print(f"\n❌ Error: {result['error']}")
