from flask import Flask, request, jsonify, render_template
import joblib
import numpy as np
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)

# --- Configuration ---
RESULTS_FILE = 'quiz_results.csv'

# --- Model and Encoder Loading ---
try:
    model = joblib.load('domain_recommendation_model.pkl')
    le_interest = joblib.load('interest_encoder.pkl')
    le_domain = joblib.load('domain_encoder.pkl')
except FileNotFoundError:
    print("Error: Model or encoder files not found. Please run model_improvement.py first.")
    model, le_interest, le_domain = None, None, None

# --- Routes ---
@app.route('/')
def home():
    """Renders the main quiz page."""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """Receives quiz data, predicts the domain, saves the result, and returns a redirect URL."""
    if not all([model, le_interest, le_domain]):
         return jsonify({'error': 'Model is not loaded. Please check server logs.'}), 500
         
    try:
        data = request.get_json(force=True)
        
        # --- Extract Base Data ---
        name = data.get('name')
        email = data.get('email')
        primary_interest = data.get('primary_interest')
        years_experience = int(data.get('years_experience'))
        
        # Extract the 15 quiz scores, ensuring they are in order Q1 to Q15
        quiz_scores = [data[f'q{i}'] for i in range(1, 16)]

        # --- Feature Preparation (Step 1: Encoding) ---
        try:
            interest_encoded = le_interest.transform([primary_interest])[0]
        except ValueError:
            interest_encoded = -1 # Handle unseen labels

        # --- Feature Engineering (Step 2: Create Average Features) ---
        # THIS IS THE CRITICAL FIX
        # This block mirrors the feature engineering from model_improvement.py
        programming_avg = np.mean(quiz_scores[0:3]) # Q1, Q2, Q3
        math_avg = np.mean(quiz_scores[3:6])       # Q4, Q5, Q6
        systems_avg = np.mean(quiz_scores[6:9])      # Q7, Q8, Q9
        design_avg = np.mean(quiz_scores[9:12])      # Q10, Q11, Q12
        comm_avg = np.mean(quiz_scores[12:15])     # Q13, Q14, Q15

        # --- Construct the Final Feature Vector (22 Features) ---
        # The order MUST EXACTLY MATCH the training script
        final_features_list = [
            interest_encoded,
            years_experience
        ] + quiz_scores + [
            programming_avg,
            math_avg,
            systems_avg,
            design_avg,
            comm_avg
        ]
        
        final_features = np.array(final_features_list).reshape(1, -1)

        # --- Prediction ---
        prediction_encoded = model.predict(final_features)
        predicted_domain = le_domain.inverse_transform(prediction_encoded)[0]

        # --- Save Result ---
        new_result = {
            'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'Name': name,
            'Email': email,

            'Recommended_Domain': predicted_domain
        }
        df_new = pd.DataFrame([new_result])
        df_new.to_csv(RESULTS_FILE, mode='a', header=not os.path.exists(RESULTS_FILE), index=False)

        # --- Respond with Redirect URL ---
        return jsonify({'redirect_url': f'/dashboard?email={email}'})

    except Exception as e:
        print(f"Error during prediction: {e}")
        return jsonify({'error': str(e)}), 400

@app.route('/dashboard')
def dashboard():
    """Displays a personalized dashboard with current and past results."""
    user_email = request.args.get('email')
    if not user_email:
        return "Error: No user specified.", 400

    try:
        if not os.path.exists(RESULTS_FILE):
            return render_template('dashboard.html', results=[]) # Render empty dashboard
            
        df = pd.read_csv(RESULTS_FILE)
        user_results = df[df['Email'] == user_email].sort_values(by='Timestamp', ascending=False)
        
        if user_results.empty:
             return render_template('dashboard.html', results=[], name="New User")

        results_list = user_results.to_dict('records')
        return render_template('dashboard.html', results=results_list)

    except Exception as e:
        print(f"Error loading dashboard: {e}")
        return "An error occurred while loading the dashboard.", 500

if __name__ == '__main__':
    app.run(debug=True)

