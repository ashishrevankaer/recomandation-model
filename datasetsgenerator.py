import pandas as pd
import numpy as np
import random
from faker import Faker

# Initialize Faker
fake = Faker()

# --- Configuration ---
NUM_STUDENTS = 3000
DOMAINS = [
    'Software Development', 'Data Science', 'Cloud Engineering', 
    'Cybersecurity', 'DevOps', 'Data Analysis', 
    'UX/UI Design', 'AI/ML Engineering', 'Network Engineering'
]

QUESTION_CATEGORIES = {
    'Programming_Logic': ['Q1', 'Q2', 'Q3'],
    'Math_Statistics': ['Q4', 'Q5', 'Q6'],
    'Systems_Architecture': ['Q7', 'Q8', 'Q9'],
    'Design_Creativity': ['Q10', 'Q11', 'Q12'],
    'Communication_Collaboration': ['Q13', 'Q14', 'Q15']
}

# --- 1. Define Expert Profiles (Archetypes) for each Domain ---
# Each profile defines the MEAN score for each category. We'll add noise later.
DOMAIN_PROFILES = {
    'Software Development': {'Programming_Logic': 9, 'Math_Statistics': 6, 'Systems_Architecture': 8, 'Design_Creativity': 4, 'Communication_Collaboration': 7},
    'Data Science': {'Programming_Logic': 8, 'Math_Statistics': 9, 'Systems_Architecture': 6, 'Design_Creativity': 5, 'Communication_Collaboration': 8},
    'Cloud Engineering': {'Programming_Logic': 7, 'Math_Statistics': 5, 'Systems_Architecture': 9, 'Design_Creativity': 4, 'Communication_Collaboration': 7},
    'Cybersecurity': {'Programming_Logic': 7, 'Math_Statistics': 6, 'Systems_Architecture': 9, 'Design_Creativity': 5, 'Communication_Collaboration': 7},
    'DevOps': {'Programming_Logic': 8, 'Math_Statistics': 5, 'Systems_Architecture': 9, 'Design_Creativity': 4, 'Communication_Collaboration': 8},
    'Data Analysis': {'Programming_Logic': 6, 'Math_Statistics': 8, 'Systems_Architecture': 5, 'Design_Creativity': 6, 'Communication_Collaboration': 9},
    'UX/UI Design': {'Programming_Logic': 4, 'Math_Statistics': 4, 'Systems_Architecture': 5, 'Design_Creativity': 9, 'Communication_Collaboration': 8},
    'AI/ML Engineering': {'Programming_Logic': 9, 'Math_Statistics': 9, 'Systems_Architecture': 7, 'Design_Creativity': 5, 'Communication_Collaboration': 7},
    'Network Engineering': {'Programming_Logic': 6, 'Math_Statistics': 5, 'Systems_Architecture': 9, 'Design_Creativity': 4, 'Communication_Collaboration': 6}
}

def generate_scores_from_profile(domain):
    """Generates realistic scores for a student based on a domain profile."""
    profile = DOMAIN_PROFILES[domain]
    scores = {}
    
    for category, questions in QUESTION_CATEGORIES.items():
        mean_score = profile[category]
        for q in questions:
            # Generate a score with a standard deviation of ~1.5 to add realism
            score = int(np.random.normal(loc=mean_score, scale=1.5))
            # Clamp the score between 1 and 10
            scores[q] = max(1, min(10, score))
            
    return scores

def create_improved_dataset(num_students):
    """Generates the full high-quality dataset."""
    student_data = []
    for i in range(num_students):
        # 2. First, assign a domain to the student
        recommended_domain = random.choice(DOMAINS)
        
        # 3. Then, generate scores based on that domain's profile
        scores = generate_scores_from_profile(recommended_domain)
        
        student_record = {
            'StudentID': 2000 + i,
            'Name': fake.name(),
            'Primary_Interest': random.choice(['Development', 'Data', 'Infrastructure', 'Security', 'Design']),
            'Years_Experience': random.choices([0, 1, 2, 3, 4], weights=[0.5, 0.2, 0.15, 0.1, 0.05], k=1)[0]
        }
        
        student_record.update(scores)
        student_record['Recommended_Domain'] = recommended_domain
        
        student_data.append(student_record)
        
    return pd.DataFrame(student_data)

# --- Main execution ---
if __name__ == "__main__":
    print(f"Generating improved dataset for {NUM_STUDENTS} students...")
    
    dataset = create_improved_dataset(NUM_STUDENTS)
    
    column_order = ['StudentID', 'Name', 'Primary_Interest', 'Years_Experience'] + \
                   [f'Q{i}' for i in range(1, 16)] + \
                   ['Recommended_Domain']
    dataset = dataset[column_order]

    output_filename = 'improved_student_data.csv'
    dataset.to_csv(output_filename, index=False)
    
    print(f"Dataset successfully generated and saved as '{output_filename}'")
    print("\nData distribution:")
    print(dataset['Recommended_Domain'].value_counts())
    print("\nFirst 5 rows of the new dataset:")
    print(dataset.head())
