
import pandas as pd
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from tensorflow.keras.utils import to_categorical
import joblib
import os
try:
    from .model_factory import create_cnn_lstm_model
    from .generate_data import generate_synthetic_data
except (ImportError, ValueError):
    from model_factory import create_cnn_lstm_model
    from generate_data import generate_synthetic_data

# Constants
DATA_PATH = 'data/synthetic_traffic.csv'
MODEL_PATH = 'models/cnn_lstm_model.h5'
SCALER_PATH = 'models/scaler.pkl'
ENCODER_PATH = 'models/encoder.pkl'

def train_model():
    # 1. Load or Generate Data
    if not os.path.exists(DATA_PATH):
        print("Generating data...")
        df = generate_synthetic_data()
        df.to_csv(DATA_PATH, index=False)
    else:
        print("Loading data...")
        df = pd.read_csv(DATA_PATH)

    # 2. Preprocessing
    X = df.drop('class', axis=1).values
    y = df['class'].values

    # Encode labels
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    y_categorical = to_categorical(y_encoded)
    
    # Save encoder
    joblib.dump(le, ENCODER_PATH)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y_categorical, test_size=0.2, random_state=42)

    # Scale features
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    # Save scaler
    joblib.dump(scaler, SCALER_PATH)

    # Reshape for CNN-LSTM (samples, timesteps, features)
    # Here we treat each feature as a timestep for simplicity in this demo, 
    # or we can view it as 1 timestep with N features. 
    # Let's do (samples, features, 1) to treat features as a sequence.
    X_train = X_train.reshape(X_train.shape[0], X_train.shape[1], 1)
    X_test = X_test.reshape(X_test.shape[0], X_test.shape[1], 1)

    # 3. Build Model
    input_shape = (X_train.shape[1], 1)
    num_classes = y_categorical.shape[1]
    model = create_cnn_lstm_model(input_shape, num_classes)

    # 4. Train
    print("Training model...")
    model.fit(X_train, y_train, epochs=10, batch_size=32, validation_data=(X_test, y_test))

    # 5. Evaluate
    loss, accuracy = model.evaluate(X_test, y_test)
    print(f"Test Accuracy: {accuracy * 100:.2f}%")

    # 6. Save Model
    model.save(MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    # Ensure directories exist
    os.makedirs('data', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    
    train_model()
