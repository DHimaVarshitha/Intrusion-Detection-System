
import pandas as pd
import numpy as np
import joblib
from sklearn.preprocessing import StandardScaler

# Constants
SCALER_PATH = 'models/scaler.pkl'
FEATURES_PATH = 'models/feature_names.npy'

def preprocess_traffic(df):
    """
    Preprocesses the uploaded network traffic data for inference.
    Uses 77 features defined during training.
    """
    # Load feature names and scaler
    feature_names = np.load(FEATURES_PATH, allow_pickle=True)
    scaler = joblib.load(SCALER_PATH)
    
    # Check if we need to map CIC-IDS2017 columns to the ones used in training
    # The training dataset used the exact CIC-IDS2017 column names (mostly)
    # But often datasets have leading/trailing spaces or different case
    
    # 1. Clean column names
    df.columns = df.columns.str.strip()
    
    # 2. Handle missing features
    missing_features = [f for f in feature_names if f not in df.columns]
    if missing_features:
        print(f"Adding missing features as 0: {len(missing_features)}")
        for f in missing_features:
            df[f] = 0
            
    # 3. Keep only required features in correct order
    X = df[feature_names].copy()
    
    # 4. Handle NaN & Inf (Critical for stability)
    X.replace([np.inf, -np.inf], np.nan, inplace=True)
    X.fillna(0, inplace=True)
    
    # 5. Type cast
    X = X.astype(np.float32)
    
    # Scale features
    X_scaled = scaler.transform(X)
    
    # Reshape for CNN-LSTM (samples, features, 1)
    X_reshaped = X_scaled.reshape(X_scaled.shape[0], X_scaled.shape[1], 1)
    
    return X_reshaped

