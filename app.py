import os
import pandas as pd
import numpy as np
import torch
import joblib
from flask import Flask, request, render_template, jsonify
from src.preprocess import preprocess_traffic
from src.utils import get_precautions, get_severity, log_alert
from src.model_utils_torch import load_torch_model, predict_with_torch

app = Flask(__name__)

# Constants
MODEL_PATH = 'models/cnn_lstm_model.pth' # PyTorch model
ENCODER_PATH = 'models/label_classes.npy' # Note: label_classes.npy instead of encoder.pkl
UPLOAD_FOLDER = 'uploads'

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load Model and Encoder
print("Loading PyTorch model and artifacts...")
try:
    # Load label classes directly (it serves as our encoder)
    classes = np.load(ENCODER_PATH, allow_pickle=True)
    # Mock an encoder object for inverse_transform
    class MockEncoder:
        def __init__(self, classes): self.classes_ = classes
        def inverse_transform(self, indices): return self.classes_[indices]
    
    encoder = MockEncoder(classes)
    model = load_torch_model(MODEL_PATH, len(classes))
    print("PyTorch Model loaded successfully.")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None
    encoder = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if not model or not encoder:
        return jsonify({'error': 'Model not loaded.'}), 500

    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded.'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400

    try:
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)
        
        # Read file based on extension
        ext = file.filename.rsplit('.', 1)[1].lower()
        if ext == 'csv':
            df = pd.read_csv(filepath)
        elif ext in ['xls', 'xlsx']:
            df = pd.read_excel(filepath)
        elif ext == 'json':
            df = pd.read_json(filepath)
        else:
            return jsonify({'error': 'Unsupported file format. Please upload CSV, Excel, or JSON.'}), 400
        
        # Preprocess
        X = preprocess_traffic(df)

        # Predict with PyTorch
        predicted_labels, confidences = predict_with_torch(model, X, encoder)

        # Aggregate results
        from collections import Counter
        counts = Counter(predicted_labels)
        most_common_attack, count = counts.most_common(1)[0]
        
        # Calculate average confidence for the most common attack
        mask = predicted_labels == most_common_attack
        avg_confidence = np.mean(confidences[mask])
        
        # Log alert
        if most_common_attack != 'Benign':
            log_alert(most_common_attack, avg_confidence, file.filename)

        severity = get_severity(most_common_attack)
        precautions = get_precautions(most_common_attack)

        result = {
            'attack_type': most_common_attack,
            'confidence': f"{avg_confidence:.2f}",
            'severity': severity,
            'precautions': precautions,
            'details': f"Analyzed {len(df)} packets. Found {count} instances of {most_common_attack}."
        }
        
        return jsonify(result)

    except Exception as e:
        print(f"Error during prediction: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/logs')
def get_logs():
    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "alerts.log")
    if not os.path.exists(log_path):
        return jsonify([])
    
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            # Get last 10 logs, reversed so newest is first
            recent_logs = [line.strip() for line in lines[-10:]][::-1]
            return jsonify(recent_logs)
    except Exception as e:
        print(f"ERROR reading logs: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
