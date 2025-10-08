import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import xgboost as xgb
import joblib

# --- 1. Load the dataset ---
try:
    data = pd.read_csv('improved_student_data.csv')
except FileNotFoundError:
    print("Error: 'improved_student_data.csv' not found. Make sure the dataset file is in the correct directory.")
    exit()

# --- 2. Preprocessing ---
data = data.drop(['StudentID', 'Name'], axis=1)
le_interest = LabelEncoder()
data['Primary_Interest'] = le_interest.fit_transform(data['Primary_Interest'])
le_domain = LabelEncoder()
y_encoded = le_domain.fit_transform(data['Recommended_Domain'])
X_raw = data.drop('Recommended_Domain', axis=1)

# --- 3. Feature Engineering ---
print("Creating engineered features...")
X_engineered = X_raw.copy()
X_engineered['Programming_Avg'] = X_raw[['Q1', 'Q2', 'Q3']].mean(axis=1)
X_engineered['Math_Avg'] = X_raw[['Q4', 'Q5', 'Q6']].mean(axis=1)
X_engineered['Systems_Avg'] = X_raw[['Q7', 'Q8', 'Q9']].mean(axis=1)
X_engineered['Design_Avg'] = X_raw[['Q10', 'Q11', 'Q12']].mean(axis=1)
X_engineered['Comm_Avg'] = X_raw[['Q13', 'Q14', 'Q15']].mean(axis=1)

X = X_engineered
y = y_encoded

# --- 4. Split the data ---
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# --- 5. Hyperparameter Tuning with GridSearchCV ---
print("\n--- Starting Hyperparameter Tuning for XGBoost ---")
print("This may take a few minutes...")

# Define the parameter grid to search
# We're testing different numbers of trees, tree depths, learning rates, and data sampling rates
param_grid = {
    'n_estimators': [100, 200, 300],
    'max_depth': [5, 7, 10],
    'learning_rate': [0.05, 0.1, 0.2],
    'subsample': [0.8, 1.0]
}

# Initialize the XGBoost classifier
xgb_model = xgb.XGBClassifier(
    objective='multi:softmax',
    num_class=len(le_domain.classes_),
    use_label_encoder=False,
    eval_metric='mlogloss',
    random_state=42
)

# Initialize GridSearchCV
# cv=5 means 5-fold cross-validation
# n_jobs=-1 uses all available CPU cores to speed up the search
grid_search = GridSearchCV(
    estimator=xgb_model,
    param_grid=param_grid,
    scoring='accuracy',
    cv=5,
    n_jobs=-1,
    verbose=2
)

# Fit the grid search to the data
grid_search.fit(X_train, y_train)

# --- 6. Get the Best Model and Evaluate ---
print("\n--- Tuning Complete ---")
print(f"Best Parameters Found: {grid_search.best_params_}")

# The best model found by the search
best_model = grid_search.best_estimator_

# Evaluate the best model on the test set
y_pred = best_model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"\nOptimized XGBoost Model Accuracy: {accuracy * 100:.2f}%")
print("\nClassification Report for the Best Model:")
print(classification_report(y_test, y_pred, target_names=le_domain.classes_))

# --- 7. Save the final, optimized model and encoders ---
joblib.dump(best_model, 'domain_recommendation_model.pkl')
joblib.dump(le_interest, 'interest_encoder.pkl')
joblib.dump(le_domain, 'domain_encoder.pkl')

print("\nBest model and encoders have been saved successfully.")