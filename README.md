# Smart AI Electricity Predictor

An AI-powered web application that predicts your next month's electricity bill based on historical usage data, temperature, and number of residents. It uses a trained LSTM (Long Short-Term Memory) neural network.

## Setup Instructions

1. **Install Dependencies**
   Open your terminal/command prompt and run:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   - On Windows: Simply double-click on `run.bat`
   - Or via terminal: Run `python app.py`

3. **Access the Web App**
   Open your browser and navigate to [http://localhost:5000](http://localhost:5000).

## Project Structure
- `app.py`: The Flask web server.
- `electricity_lstm.py`: Script to train the LSTM model.
- `predict_bill.py`: Command-line script to test prediction manually.
- `templates/`: Contains the frontend HTML file.
- `static/`: Contains the frontend CSS and JavaScript.
- `generate_dataset.py`: Script to simulate the historical dataset.
```
