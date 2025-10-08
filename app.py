import os
import json
from datetime import datetime
import numpy as np
import pandas as pd
import joblib  # Make sure joblib is imported
from flask import Flask, request, jsonify, render_template, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

# --- App Initialization ---
app = Flask(__name__)
app.config['SECRET_KEY'] = 'a-very-secret-key-that-should-be-changed'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- Configuration for CSV output ---
SUBMISSIONS_CSV_FILE = 'submissions.csv'

# --- Model & Resource Loading ---
# This block is critical. It loads all necessary files when the app starts.
try:
    model = joblib.load('domain_recommendation_model.pkl')
    le_interest = joblib.load('interest_encoder.pkl')
    # THIS LINE IS NOW CORRECTED
    le_domain = joblib.load('domain_encoder.pkl') 
    with open('static/resources.json', 'r') as f:
        resources_data = json.load(f)
    print("✅ Models and resources loaded successfully!")
except FileNotFoundError as e:
    print(f"❌ CRITICAL ERROR: A required file was not found: {e}")
    print("Please run 'python model.py' to generate the model files.")
    model, le_interest, le_domain, resources_data = None, None, None, {}
except Exception as e:
    print(f"❌ CRITICAL ERROR loading files: {e}")
    model, le_interest, le_domain, resources_data = None, None, None, {}


# --- Database Models ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(150), nullable=False)
    name = db.Column(db.String(100))
    def set_password(self, password): self.password_hash = generate_password_hash(password)
    def check_password(self, password): return check_password_hash(self.password_hash, password)

class Submission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    recommended_domain = db.Column(db.String(100))
    top_recommendations = db.Column(db.Text)
    strengths = db.Column(db.Text)
    user = db.relationship('User', backref=db.backref('submissions', lazy=True))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Helper Function to Save to CSV ---
def save_to_csv(data):
    df = pd.DataFrame([data])
    df.to_csv(SUBMISSIONS_CSV_FILE, mode='a', header=not os.path.exists(SUBMISSIONS_CSV_FILE), index=False)

# ... (The rest of the file is unchanged. All your routes like /signup, /login, /predict, etc. are the same as before) ...

# --- Routes (Authentication, Home, Quiz) ---
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form.get('email')
        name = request.form.get('name')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email address already exists.')
            return redirect(url_for('signup'))

        # Create and save the new user
        new_user = User(email=email, name=name)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        # **NEW IMPROVEMENT STARTS HERE**
        # Check if there are recent guest results in the session
        if 'guest_results' in session:
            guest_results = session.get('guest_results')
            
            # Create a submission object from the guest results
            top_recs = guest_results.get('top_recommendations', [])
            predicted_domain = top_recs[0]['domain'] if top_recs else "Unknown"
            
            submission = Submission(
                user_id=new_user.id, # Link to the NEW user
                recommended_domain=predicted_domain,
                top_recommendations=json.dumps(top_recs),
                strengths=json.dumps(guest_results.get('strengths', {}))
            )
            db.session.add(submission)
            db.session.commit()
            
            # Clear the guest results from the session
            session.pop('guest_results', None)
        # **IMPROVEMENT ENDS HERE**
        
        # Log the new user in and send them to their roadmap
        login_user(new_user)
        return redirect(url_for('roadmap'))
        
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email'); password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash('Please check your login details and try again.'); return redirect(url_for('login'))
        login_user(user)
        return redirect(url_for('roadmap'))
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user(); return redirect(url_for('home'))

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/quiz')
def quiz():
    return render_template('index.html', user_email=getattr(current_user, 'email', ''), user_name=getattr(current_user, 'name', ''))

# --- Main Prediction and Data Saving Logic ---
@app.route('/predict', methods=['POST'])
def predict():
    if not model: return jsonify({'error': 'Model is not loaded. Please check server console for errors.'}), 500
    data = request.get_json(force=True)
    quiz_scores = [data[f'q{i}'] for i in range(1, 16)]
    primary_interest = data.get('primary_interest'); years_experience = int(data.get('years_experience'))
    try: interest_encoded = le_interest.transform([primary_interest])[0]
    except ValueError: interest_encoded = -1
    averages = [np.mean(quiz_scores[i:i+3]) for i in range(0, 15, 3)]
    strengths = {'Programming': averages[0], 'Math & Stats': averages[1], 'Systems': averages[2], 'Design': averages[3], 'Communication': averages[4]}
    final_features_list = [interest_encoded, years_experience] + quiz_scores + averages
    final_features = np.array(final_features_list).reshape(1, -1)
    probabilities = model.predict_proba(final_features)[0]
    top3_indices = np.argsort(probabilities)[-3:][::-1]
    top3_domains = le_domain.inverse_transform(top3_indices); top3_probs = probabilities[top3_indices]
    top_recommendations = [{'domain': d, 'score': round(p * 100)} for d, p in zip(top3_domains, top3_probs)]
    predicted_domain = top_recommendations[0]['domain']
    submission_data = {'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 'Name': data.get('name', 'Guest'), 'Email': data.get('email', 'N/A'), 'UserID': getattr(current_user, 'id', 'Guest'), 'Recommended_Domain': predicted_domain, 'Top_Recommendations': json.dumps(top_recommendations), 'Strengths': json.dumps(strengths)}
    save_to_csv(submission_data)
    if current_user.is_authenticated:
        submission = Submission(user_id=current_user.id, recommended_domain=predicted_domain, top_recommendations=json.dumps(top_recommendations), strengths=json.dumps(strengths))
        db.session.add(submission); db.session.commit()
        return jsonify({'redirect_url': url_for('roadmap')})
    else:
        session['guest_results'] = {'top_recommendations': top_recommendations, 'strengths': strengths, 'name': data.get('name', 'Guest')}
        return jsonify({'redirect_url': url_for('result')})

# --- Result and Dashboard Routes ---
@app.route('/result')
def result():
    results = session.get('guest_results', None)
    if not results: return redirect(url_for('quiz'))
    session.pop('guest_results', None)
    return render_template('result.html', name=results['name'], top_recommendations=results['top_recommendations'], strengths=results['strengths'])

@app.route('/dashboard')
@login_required
def dashboard():
    user_submissions = Submission.query.filter_by(user_id=current_user.id).order_by(Submission.timestamp.desc()).all()
    if not user_submissions: return render_template('dashboard.html', name=current_user.name, history=[])
    latest_submission = user_submissions[0]
    top_recs = json.loads(latest_submission.top_recommendations)
    strengths = json.loads(latest_submission.strengths)
    history_data = [{'Timestamp': s.timestamp.strftime("%Y-%m-%d %H:%M:%S"), 'Recommended_Domain': s.recommended_domain} for s in user_submissions]
    return render_template('dashboard.html', name=current_user.name, top_recommendations=top_recs, strengths=strengths, history=history_data)

@app.route('/roadmap')
@login_required
def roadmap():
    latest_submission = Submission.query.filter_by(user_id=current_user.id).order_by(Submission.timestamp.desc()).first()
    if latest_submission:
        domain = latest_submission.recommended_domain
        resources = resources_data.get(domain)
        return render_template('roadmap.html', domain=domain, resources=resources)
    return render_template('roadmap.html', resources=None)

# --- Main Run Block ---
if __name__ == '__main__':
    with app.app_context():
        if not os.path.exists('users.db'):
            db.create_all()
            print("Database created!")
    app.run(debug=True)