"""
Flask Web Application for Fake News Detection
Provides REST API and interactive web interface
Uses GPT-3.5-Turbo for AI-powered classification
"""

import os
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from src.gpt_predictor import GPTNewsPredictor

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize predictor
predictor = None
api_key_error = None


def initialize_predictor():
    """Initialize the GPT predictor on app startup"""
    global predictor, api_key_error
    
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        api_key_error = "OPENAI_API_KEY environment variable not set"
        print("\n" + "!"*60)
        print("⚠️  WARNING: OpenAI API Key not found!")
        print("!"*60)
        print("\nTo use this application, set your OpenAI API key:")
        print("\nOn Windows (PowerShell):")
        print("  $env:OPENAI_API_KEY='sk-your-key-here'")
        print("\nOn Windows (CMD):")
        print("  set OPENAI_API_KEY=sk-your-key-here")
        print("\nOn macOS/Linux:")
        print("  export OPENAI_API_KEY='sk-your-key-here'")
        print("\nGet your API key from: https://platform.openai.com/api-keys")
        print("!"*60 + "\n")
        return
    
    try:
        predictor = GPTNewsPredictor(api_key=api_key)
        print("✅ GPT-3.5-Turbo model initialized successfully!")
    except Exception as e:
        api_key_error = str(e)
        print(f"\n⚠️  ERROR initializing GPT predictor: {e}\n")


@app.route('/')
def index():
    """Home page"""
    if predictor is None:
        model_status = f"Error: {api_key_error}" if api_key_error else "Not initialized"
        return render_template('index.html', model_loaded=False, error=model_status)
    return render_template('index.html', model_loaded=True)


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    model_loaded = predictor is not None
    
    if not model_loaded:
        return jsonify({
            'status': 'API is running',
            'model_loaded': False,
            'error': api_key_error or 'Model not initialized',
            'version': '2.0'
        }), 200
    
    return jsonify({
        'status': 'API is running',
        'model_loaded': True,
        'model': 'GPT-3.5-Turbo',
        'version': '2.0'
    }), 200


@app.route('/api/predict', methods=['POST'])
def predict():
    """
    API endpoint for prediction using GPT
    
    Expected JSON:
    {
        "text": "news article text"
    }
    
    Returns:
    {
        "success": bool,
        "prediction": "FAKE NEWS" or "REAL NEWS",
        "confidence": float,
        "probability_fake": float,
        "probability_real": float,
        "reasoning": str
    }
    """
    if predictor is None:
        return jsonify({
            'success': False,
            'error': 'GPT model not initialized. Check your OpenAI API key.'
        }), 503
    
    # Get request data
    data = request.get_json()
    
    if not data or 'text' not in data:
        return jsonify({
            'success': False,
            'error': 'No text provided in request'
        }), 400
    
    news_text = data.get('text', '').strip()
    
    if not news_text:
        return jsonify({
            'success': False,
            'error': 'Text cannot be empty'
        }), 400
    
    if len(news_text) < 50:
        return jsonify({
            'success': False,
            'error': 'Text must be at least 50 characters'
        }), 400
    
    if len(news_text) > 5000:
        return jsonify({
            'success': False,
            'error': 'Text cannot exceed 5000 characters'
        }), 400
    
    try:
        # Make prediction using GPT
        result = predictor.predict(news_text)
        
        return jsonify({
            'success': True,
            'prediction': result['prediction'],
            'confidence': result['confidence'],
            'probability_fake': result['probabilities']['fake'],
            'probability_real': result['probabilities']['real'],
            'reasoning': result['reasoning'],
            'model': result['model']
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error during prediction: {str(e)}'
        }), 500


@app.route('/api/predict-batch', methods=['POST'])
def predict_batch():
    """
    Batch prediction endpoint
    
    Expected JSON:
    {
        "texts": ["article1", "article2", ...]
    }
    """
    if predictor is None:
        return jsonify({
            'success': False,
            'error': 'GPT model not initialized'
        }), 503
    
    data = request.get_json()
    
    if not data or 'texts' not in data:
        return jsonify({
            'success': False,
            'error': 'No texts provided'
        }), 400
    
    texts = data.get('texts', [])
    
    if not isinstance(texts, list):
        return jsonify({
            'success': False,
            'error': 'texts must be a list'
        }), 400
    
    results = []
    for text in texts:
        try:
            result = predictor.predict(text)
            results.append({
                'success': True,
                **result
            })
        except Exception as e:
            results.append({
                'success': False,
                'error': str(e)
            })
    
    return jsonify({
        'success': True,
        'total': len(results),
        'results': results
    }), 200


@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get model information"""
    if predictor is None:
        return jsonify({
            'model_loaded': False,
            'error': 'GPT model not initialized'
        }), 200
    
    return jsonify({
        'model_loaded': True,
        'model_type': 'GPT-3.5-Turbo',
        'provider': 'OpenAI',
        'capabilities': ['Fake News Detection', 'Confidence Scoring', 'Reasoning'],
        'max_input': '5000 characters',
        'classes': ['FAKE NEWS', 'REAL NEWS']
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    # Initialize predictor
    initialize_predictor()
    
    print("\n" + "="*60)
    print("FAKE NEWS DETECTION - GPT-POWERED")
    print("="*60)
    print("\n🚀 Starting Flask application...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("🤖 Using GPT-3.5-Turbo for predictions")
    print("="*60 + "\n")
    
    # Run app
    app.run(
        debug=True,
        host='0.0.0.0',
        port=5000,
        use_reloader=False  # Disable reloader to avoid reinitialization
    )
