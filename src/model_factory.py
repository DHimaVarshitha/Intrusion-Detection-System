
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, LSTM, Conv1D, MaxPooling1D, Flatten, Dropout

def create_cnn_lstm_model(input_shape, num_classes):
    """Creates a CNN-LSTM model for intrusion detection."""
    model = Sequential()
    
    # CNN Layer
    model.add(Conv1D(filters=64, kernel_size=3, activation='relu', input_shape=input_shape))
    model.add(MaxPooling1D(pool_size=2))
    model.add(Dropout(0.2))

    # LSTM Layer
    model.add(LSTM(64, return_sequences=False))
    model.add(Dropout(0.2))

    # Dense Layer
    model.add(Dense(32, activation='relu'))
    
    # Output Layer
    model.add(Dense(num_classes, activation='softmax'))
    
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    
    return model
