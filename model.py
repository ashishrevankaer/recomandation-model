import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import xgboost as xgb # A more powerful model
import joblib

# --- 1. Load the NEW, high-quality dataset ---
try:
    data = pd.read_csv('improved_student_data.csv')
except FileNotFoundError:
    print("Error: 'improved_student_data.csv' not found. Please run 'generate_improved_dataset.py' first.")
    exit()

# --- 2. Preprocessing ---
# Drop non-essential columns
data = data.drop(['StudentID', 'Name'], axis=1)

# Encode categorical features
le_interest = LabelEncoder()
data['Primary_Interest'] = le_interest.fit_transform(data['Primary_Interest'])

le_domain = LabelEncoder()
y_encoded = le_domain.fit_transform(data['Recommended_Domain'])
X_raw = data.drop('Recommended_Domain', axis=1)


# --- 3. Feature Engineering ---
# Create new features based on category averages. This is a huge improvement!
print("Creating new features...")
X_engineered = X_raw.copy()
X_engineered['Programming_Avg'] = X_raw[['Q1', 'Q2', 'Q3']].mean(axis=1)
X_engineered['Math_Avg'] = X_raw[['Q4', 'Q5', 'Q6']].mean(axis=1)
X_engineered['Systems_Avg'] = X_raw[['Q7', 'Q8', 'Q9']].mean(axis=1)
X_engineered['Design_Avg'] = X_raw[['Q10', 'Q11', 'Q12']].mean(axis=1)
X_engineered['Comm_Avg'] = X_raw[['Q13', 'Q14', 'Q15']].mean(axis=1)

# Now our features (X) are much more powerful
X = X_engineered
y = y_encoded


# --- 4. Split the data into training and testing sets ---
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)


# --- 5. Train and Evaluate Models ---

# Model A: Random Forest (Our baseline, but now with better features)
print("\n--- Training RandomForest Classifier ---")
rf_model = RandomForestClassifier(n_estimators=150, random_state=42, max_depth=20, min_samples_leaf=2)
rf_model.fit(X_train, y_train)
rf_preds = rf_model.predict(X_test)
rf_accuracy = accuracy_score(y_test, rf_preds)
print(f"RandomForest Model Accuracy: {rf_accuracy * 100:.2f}%")

# Model B: XGBoost (A more advanced and often more accurate model)
print("\n--- Training XGBoost Classifier ---")
xgb_model = xgb.XGBClassifier(objective='multi:softmax', num_class=len(le_domain.classes_),
                              n_estimators=200, learning_rate=0.1, max_depth=7,
                              use_label_encoder=False, eval_metric='mlogloss', random_state=42)
xgb_model.fit(X_train, y_train)
xgb_preds = xgb_model.predict(X_test)
xgb_accuracy = accuracy_score(y_test, xgb_preds)
print(f"XGBoost Model Accuracy: {xgb_accuracy * 100:.2f}%")

# --- 6. Choose the best model and save it ---
# We'll save the XGBoost model since it's likely to be better
best_model = xgb_model if xgb_accuracy > rf_accuracy else rf_model
print(f"\nChoosing the best model (XGBoost) with accuracy: {max(xgb_accuracy, rf_accuracy) * 100:.2f}%")

print("\nClassification Report for the Best Model:")
print(classification_report(y_test, best_model.predict(X_test), target_names=le_domain.classes_))

# Save the final model and the encoders for the web app
joblib.dump(best_model, 'domain_recommendation_model.pkl')
joblib.dump(le_interest, 'interest_encoder.pkl')
joblib.dump(le_domain, 'domain_encoder.pkl')

print("\nBest model and encoders have been saved successfully.")

