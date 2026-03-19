import os
import random
import json
import pickle

import numpy as np
import nltk
from nltk.stem import WordNetLemmatizer
from tensorflow.keras.models import load_model
from flask import Flask, request, jsonify
from flask_cors import CORS

# ── NLTK resources ──────────────────────────────────────────────────────────
import ssl
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

lemmatizer = WordNetLemmatizer()
for _res in ('punkt', 'punkt_tab', 'wordnet'):
    try:
        nltk.download(_res, quiet=True)
    except Exception as _e:
        print(f"Warning: couldn't download NLTK resource {_res}: {_e}")

# ── Load model artefacts ─────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, 'intent.json'), 'r', encoding='utf-8') as f:
    intents = json.load(f)

words   = pickle.load(open(os.path.join(BASE_DIR, 'words.pkl'),   'rb'))
classes = pickle.load(open(os.path.join(BASE_DIR, 'classes.pkl'), 'rb'))
model   = load_model(os.path.join(BASE_DIR, 'chatbot_model (1).h5'))

# ── NLP helpers ──────────────────────────────────────────────────────────────
def clean_up_sentence(sentence: str):
    tokens = nltk.word_tokenize(sentence)
    return [lemmatizer.lemmatize(w.lower()) for w in tokens]

def bag_of_words(sentence: str) -> np.ndarray:
    sentence_words = clean_up_sentence(sentence)
    bag = [0] * len(words)
    for w in sentence_words:
        for i, word in enumerate(words):
            if word == w:
                bag[i] = 1
    return np.array(bag)

def predict_class(sentence: str):
    bow = bag_of_words(sentence)
    res = model.predict(np.array([bow]), verbose=0)[0]
    ERROR_THRESHOLD = 0.25
    result = [[i, r] for i, r in enumerate(res) if r > ERROR_THRESHOLD]
    result.sort(key=lambda x: x[1], reverse=True)
    return [{'intent': classes[r[0]], 'probability': str(r[1])} for r in result]

def get_response(intents_list, intents_json) -> str:
    if not intents_list:
        return "I'm not sure what you mean. Please describe your symptoms more clearly."
    tag = intents_list[0]['intent']
    for intent in intents_json['intents']:
        if intent['tag'] == tag:
            return random.choice(intent['responses'])
    return "I couldn't find a matching condition. Please try describing your symptoms differently."

# ── Flask app ────────────────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return "Amrit AI API is running!"

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'model': 'loaded'})

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json(force=True, silent=True) or {}
    message = data.get('message', '').strip()

    if not message:
        return jsonify({'error': 'No message provided'}), 400

    try:
        predicted = predict_class(message)
        response  = get_response(predicted, intents)

        # Build the detail payload (top prediction info)
        top_intent = predicted[0] if predicted else None
        return jsonify({
            'response': response,
            'intent': top_intent['intent'] if top_intent else None,
            'confidence': float(top_intent['probability']) if top_intent else 0.0
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🏥  Amrit AI API starting on http://localhost:5000")
    app.run(debug=True, port=5000)
