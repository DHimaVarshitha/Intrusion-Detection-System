
import pandas as pd
import numpy as np
import torch
import joblib
from src.preprocess import preprocess_traffic
from src.model_utils_torch import load_torch_model, predict_with_torch

# Settings
MODEL_PATH = 'models/cnn_lstm_model.pth'
ENCODER_PATH = 'models/label_classes.npy'

def test():
    # Load labels
    classes = np.load(ENCODER_PATH, allow_pickle=True)
    class MockEncoder:
        def __init__(self, classes): self.classes_ = classes
        def inverse_transform(self, indices): return self.classes_[indices]
    encoder = MockEncoder(classes)
    
    # Load model
    model = load_torch_model(MODEL_PATH, len(classes))
    
    # Load synthetic data
    df = pd.read_csv('data/synthetic_traffic.csv')
    print(f"Loaded {len(df)} samples from synthetic data.")
    print(f"Columns in CSV: {df.columns.tolist()}")
    
    # Preprocess
    X = preprocess_traffic(df)
    print(f"Preprocessed shape: {X.shape}")
    
    # Predict
    predicted_labels, confidences = predict_with_torch(model, X, encoder)
    
    from collections import Counter
    counts = Counter(predicted_labels)
    print(f"Predictions: {counts}")
    
    # Check if any matches the 'class' column in synthetic data
    if 'class' in df.columns:
        correct = (predicted_labels == df['class']).sum()
        print(f"Accuracy on synthetic data: {correct/len(df)*100:.2f}%")

if __name__ == "__main__":
    test()
