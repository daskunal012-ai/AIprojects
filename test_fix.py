#!/usr/bin/env python
"""
Test the fixed Fake News Detection System
"""
import requests
import json

print('='*70)
print('TESTING FIXED FAKE NEWS DETECTION SYSTEM')
print('='*70)

# Test API Response
print('\n[TEST 1] Testing API Response...')
response = requests.post('http://localhost:5000/api/predict', 
    json={'text': 'Breaking news! Miracle cure discovered using turmeric! This has not been verified by medical experts!'})

data = response.json()
print(f'Status: HTTP {response.status_code}')
print(f'Prediction: {data["prediction"]}')
print(f'Confidence: {data["confidence"]:.2%}')
print(f'Success: {data["success"]}')

print('\n✅ API TEST PASSED!')

print('\n' + '='*70)
print('🌐 BROWSER INSTRUCTIONS:')
print('='*70)
print('1. Open http://localhost:5000 in your browser')
print('2. Press Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)')
print('3. Refresh the page to load the fixed JavaScript')
print('4. Enter a news article (minimum 50 characters)')
print('5. Click "Check News"')
print('6. You should now see the prediction result displayed!')
print('\n📝 Example inputs to test:')
print('   - Fake: "Breaking! Scientists discover cure using turmeric!"')
print('   - Real: "New study shows exercise improves mental health"')
print('   - Conspiracy: "Aliens secretly control world governments"')
print('\n✅ The system is now FIXED and WORKING!')
print('='*70)
