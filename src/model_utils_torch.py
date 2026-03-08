
import torch
import torch.nn as nn
import numpy as np
import joblib
import os

# ---------------- CNN-LSTM MODEL ----------------
class CNN_LSTM(nn.Module):
    def __init__(self, num_classes):
        super().__init__()
        self.conv = nn.Conv1d(1, 32, kernel_size=3, padding=1)
        self.relu = nn.ReLU()
        self.lstm = nn.LSTM(32, 64, batch_first=True)
        self.fc = nn.Linear(64, num_classes)

    def forward(self, x):
        # x shape: (batch, features, 1) -> Conv1d wants (batch, channels, features)
        x = x.permute(0, 2, 1)
        x = self.relu(self.conv(x))
        x = x.permute(0, 2, 1)
        _, (hn, _) = self.lstm(x)
        return self.fc(hn[-1])

def load_torch_model(model_path, num_classes):
    model = CNN_LSTM(num_classes)
    model.load_state_dict(torch.load(model_path, map_location="cpu"))
    model.eval()
    return model

def predict_with_torch(model, X, encoder):
    X_tensor = torch.tensor(X, dtype=torch.float32)
    with torch.no_grad():
        outputs = model(X_tensor)
        probabilities = torch.softmax(outputs, dim=1)
        conf_vals, predicted_indices = torch.max(probabilities, 1)
        
    predicted_labels = encoder.inverse_transform(predicted_indices.numpy())
    confidences = conf_vals.numpy() * 100
    
    return predicted_labels, confidences
