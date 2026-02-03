import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report

# Use absolute paths to avoid issues when called from Django
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'ml_engine', 'career_model.pkl')
ENCODER_PATH = os.path.join(BASE_DIR, 'ml_engine', 'label_encoder.pkl')

def generate_synthetic_data(samples=1000):
    np.random.seed(42)
    
    # Features: 10th%, 12th%, Stream(0,1,2), Logic(1-10), Coding(1-10), Comm(1-10), Creative(1-10)
    data = {
        'tenth_percentage': np.random.randint(50, 100, samples),
        'twelfth_percentage': np.random.randint(50, 100, samples),
        'stream': np.random.choice([0, 1, 2], samples), # 0: Science, 1: Commerce, 2: Arts
        'logical_reasoning': np.random.randint(1, 11, samples),
        'coding_skills': np.random.randint(1, 11, samples),
        'communication_skills': np.random.randint(1, 11, samples),
        'creative_writing': np.random.randint(1, 11, samples),
    }
    
    df = pd.DataFrame(data)
    
    # Logic for targets (Simplified for simulation)
    targets = []
    for _, row in df.iterrows():
        if row['coding_skills'] > 7 and row['logical_reasoning'] > 7:
            targets.append('Software Engineer')
        elif row['stream'] == 0 and row['logical_reasoning'] > 8:
            targets.append('Data Scientist')
        elif row['communication_skills'] > 8 and row['creative_writing'] > 6:
            targets.append('Content Creator / Marketer')
        elif row['stream'] == 1 and row['communication_skills'] > 7:
            targets.append('Financial Analyst')
        elif row['stream'] == 2 and row['creative_writing'] > 8:
            targets.append('Graphic Designer')
        else:
            targets.append('Business Administrator')
            
    df['career_path'] = targets
    return df

def train():
    print("Generating synthetic dataset...")
    df = generate_synthetic_data(2000)
    
    X = df.drop('career_path', axis=1)
    y = df['career_path']
    
    # Encoding target labels
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)
    
    print("Training Random Forest Classifier...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    print(f"Model Accuracy: {accuracy_score(y_test, y_pred) * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_))
    
    # Saving model and preprocessors
    print("Saving model to disk...")
    joblib.dump(model, MODEL_PATH)
    joblib.dump(le, ENCODER_PATH)
    print(f"Successfully saved {MODEL_PATH} and {ENCODER_PATH}")
    
    return float(accuracy_score(y_test, y_pred))

if __name__ == "__main__":
    train()
