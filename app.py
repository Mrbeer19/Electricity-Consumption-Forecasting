import os
from flask import Flask, jsonify, render_template, request
import pandas as pd
import numpy as np
from tensorflow.keras.models import load_model
import joblib

app = Flask(__name__)

# Load model and scaler
model_path = 'my_lstm_model.keras'
scaler_path = 'my_scaler.pkl'
dataset_path = 'electricity_dataset.csv'

# Load them once at startup
model = None
scaler = None
if os.path.exists(model_path) and os.path.exists(scaler_path):
    model = load_model(model_path)
    scaler = joblib.load(scaler_path)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    if not os.path.exists(dataset_path):
        return jsonify({'error': 'Dataset not found'}), 404
    df = pd.read_csv(dataset_path)
    # Get last 12 months for visualization
    last_12 = df.tail(12).to_dict(orient='records')
    return jsonify({'data': last_12})

@app.route('/api/add_data', methods=['POST'])
def add_data():
    if not os.path.exists(dataset_path):
        return jsonify({'error': 'Dataset not found'}), 404
        
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
    required_keys = ['Month', 'Usage', 'Temperature', 'Residents', 'Bill']
    for k in required_keys:
        if k not in data:
            return jsonify({'error': f'Missing key: {k}'}), 400
            
    df = pd.read_csv(dataset_path)
    new_row = {
        'Month': data['Month'],
        'Usage': float(data['Usage']),
        'Temperature': float(data['Temperature']),
        'Residents': int(data['Residents']),
        'Bill': float(data['Bill'])
    }
    
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(dataset_path, index=False)
    
    return jsonify({'success': True, 'message': 'Record added successfully!'})

@app.route('/api/predict', methods=['POST'])
def predict():
    if model is None or scaler is None:
         return jsonify({'error': 'Model or scaler not found.'}), 500
         
    if not os.path.exists(dataset_path):
        return jsonify({'error': 'Dataset not found'}), 404
        
    df = pd.read_csv(dataset_path)
    features = ['Usage', 'Temperature', 'Residents', 'Bill']
    last_6_months = df[features].tail(6).values 
    
    # Scale
    scaled_data = scaler.transform(last_6_months)
    X_new = np.array([scaled_data])
    
    # Predict
    predicted_scaled = model.predict(X_new)
    
    # Inverse transform
    dummy_array = np.zeros((1, len(features)))
    dummy_array[0, 3] = predicted_scaled[0][0]
    predicted_bill = scaler.inverse_transform(dummy_array)[0, 3]
    
    # Determine the next month label based on the last month in dataset
    last_month_str = df['Month'].iloc[-1]
    y, m = map(int, last_month_str.split('-'))
    if m == 12:
        next_month = f"{y+1}-01"
    else:
        next_month = f"{y}-{m+1:02d}"

    return jsonify({
        'predicted_bill': float(predicted_bill),
        'next_month': next_month
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
