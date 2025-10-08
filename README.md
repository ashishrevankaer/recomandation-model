# recomandation-model
# 🤖 Career Path AI Recommender

Welcome to the Career Path AI Recommender! This web application uses a machine learning model to help users discover a suitable career path in the tech industry based on their answers to a short quiz. It provides personalized recommendations, strengths analysis, and a detailed learning roadmap.



---

## ✨ Features

* **AI-Powered Quiz:** An intelligent quiz that assesses a user's aptitude across five key areas: Programming, Math/Stats, Systems, Design, and Communication.
* **Top 3 Recommendations:** Provides the user with their top three most suitable tech domains, complete with a percentage match score.
* **Strengths Visualization:** A dynamic radar chart that gives users a visual representation of their strongest areas.
* **User Accounts:** Secure user registration and login to save quiz history and access a persistent roadmap.
* **Personalized Roadmap:** A dedicated members-only page that provides a curated list of skills, potential job titles, and learning resources (courses, tutorials) for the user's top recommended domain.
* **Data Logging:** All quiz submissions are logged to a `submissions.csv` file for easy analysis.

---

## 🔧 Tech Stack

* **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login
* **Machine Learning:** Scikit-learn, XGBoost, Pandas, NumPy
* **Database:** SQLite
* **Frontend:** HTML, CSS, JavaScript (with Chart.js for visualization)

---

## 🚀 Setup and Installation

Follow these steps to get the application running on your local machine.

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd <your-project-folder>
```

### 2. Create and Activate a Virtual Environment
It's highly recommended to use a virtual environment to keep dependencies isolated.

* **On macOS/Linux:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
* **On Windows:**
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```

### 3. Install Dependencies
Install all the required Python libraries using the `requirements.txt` file.
```bash
pip install -r requirements.txt
```

### 4. Ensure Dataset is Present
Make sure the dataset file `improved_student_data.csv` is present in the main project directory. The model cannot be trained without it.

### 5. Train the AI Model
Run the model training script. This will use the dataset to train the XGBoost classifier and create the three essential model files (`.pkl`).
```bash
python model.py
```
You should see output indicating that the model was trained and saved successfully.

### 6. Run the Application
Start the Flask web server. The first time you run this, it will automatically create the `users.db` database file.
```bash
flask run
```
Your application should now be running! Open your web browser and go to `http://127.0.0.1:5000`.

---

##  usage

1.  **Homepage:** Visit the homepage to get an overview of the application.
2.  **Take the Quiz:** Click "Take the Quiz" and answer all the questions.
3.  **View Results:** After submitting as a guest, you'll see a temporary result page.
4.  **Sign Up:** To save your results and get a full roadmap, create an account. If you took the quiz just before signing up, your results will be automatically saved to your new account.
5.  **View Roadmap:** Once logged in, click "My Roadmap" to see your personalized learning path.
6.  **View Dashboard:** The dashboard shows your latest result and a history of all quizzes you've taken while logged in.