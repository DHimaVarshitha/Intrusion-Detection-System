# DeepGuard: Intrusion Detection System

An AI-powered Intrusion Detection System (IDS) that uses a CNN-LSTM model to detect network attacks (DoS, DDoS, Bot, etc.) from uploaded traffic data.

## Features
- **Modern Web Interface**: Easy-to-use dashboard for uploading traffic files.
- **Multi-format Support**: Accepts CSV, Excel (.xlsx, .xls), and JSON files.
- **Real-time Detection**: Analyzes traffic patterns and provides immediate feedback with confidence scores.
- **Alert Logging**: Automatically logs detected attacks to `alerts.log`.

## Project Structure
- `app.py`: Main Flask application.
- `src/`: Core logic (preprocessing, model factory, training, synthetic data generation).
- `models/`: Stored pre-trained models and preprocessing artifacts (scaler, encoder).
- `tests/`: Unit and integration tests.

## Setup
1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **(Optional) Train the Model**:
   If you want to retrain the model with fresh synthetic data:
   ```bash
   python src/train.py
   ```

## Running the Application
To start the Flask server:
```bash
python app.py
```
Open your browser and navigate to `http://127.0.0.1:5001`.

## Running Tests
To verify the system:
```bash
python -m unittest discover tests
```
