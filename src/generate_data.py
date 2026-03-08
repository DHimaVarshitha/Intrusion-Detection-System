
import pandas as pd
import numpy as np
import random

def generate_synthetic_data(num_samples=5000):
    """Generates a synthetic network traffic dataset aligned with 77 features."""
    
    # Load required feature names
    FEATURES_PATH = 'models/feature_names.npy'
    if os.path.exists(FEATURES_PATH):
        feature_names = np.load(FEATURES_PATH, allow_pickle=True).tolist()
    else:
        # Fallback to some common ones if file missing (should not happen in this setup)
        feature_names = ['Flow Duration', 'Packet Length Mean', 'Fwd Packets Length Total', 'Bwd Packets Length Total', 'SYN Flag Count']
    
    data = []
    
    # Attack types and their characteristics
    attack_types = ['Benign', 'DoS', 'DDoS', 'Bot']
    
    for _ in range(num_samples):
        attack_type = np.random.choice(attack_types, p=[0.4, 0.2, 0.2, 0.2])
        
        # Base features (simplified logic)
        if attack_type == 'Benign':
            packet_size = np.random.normal(500, 100)
            duration = np.random.normal(50000, 10000) # Microseconds
            src_bytes = np.random.normal(2000, 500)
            dst_bytes = np.random.normal(2000, 500)
            flag = 0
        elif attack_type == 'DoS':
            packet_size = np.random.normal(100, 20)
            duration = np.random.normal(1000, 500)
            src_bytes = np.random.normal(1000, 200)
            dst_bytes = np.random.normal(500, 100)
            flag = 1
        elif attack_type == 'DDoS':
            packet_size = np.random.normal(1500, 200)
            duration = np.random.normal(500, 100)
            src_bytes = np.random.normal(1000, 200)
            dst_bytes = np.random.normal(0, 50)
            flag = 1
        elif attack_type == 'Bot':
            packet_size = np.random.normal(800, 100)
            duration = np.random.normal(100000, 20000)
            src_bytes = np.random.normal(500, 100)
            dst_bytes = np.random.normal(500, 100)
            flag = 1

        # Create a dictionary for all features initialized to 0
        row = {f: 0.0 for f in feature_names}
        
        # Map our synthetic logic to specific CIC-IDS2017 feature names
        row['Flow Duration'] = max(0, duration)
        row['Packet Length Mean'] = max(0, packet_size)
        row['Fwd Packets Length Total'] = max(0, src_bytes)
        row['Bwd Packets Length Total'] = max(0, dst_bytes)
        row['SYN Flag Count'] = flag
        row['Avg Packet Size'] = row['Packet Length Mean']
        
        # Add some noise to other features to avoid pure zero vectors
        for f in feature_names:
            if row[f] == 0:
                row[f] = np.random.uniform(0, 1)

        row['class'] = attack_type
        data.append(row)
        
    df = pd.DataFrame(data)
    return df

if __name__ == "__main__":
    import os
    print("Generating synthetic dataset...")
    os.makedirs("data", exist_ok=True)
    df = generate_synthetic_data()
    df.to_csv("data/synthetic_traffic.csv", index=False)
    print("Dataset saved to data/synthetic_traffic.csv")
