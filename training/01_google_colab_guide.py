"""
CARE-INTEL: Google Colab ML Training Guide
===========================================

THIS IS THE NOTEBOOK YOU'LL RUN IN GOOGLE COLAB
Copy this code cell-by-cell into Google Colab and run it step-by-step.

Steps:
1. Create a new notebook in Google Colab: colab.research.google.com
2. Copy each cell below into separate cells in Colab
3. Run each cell and understand the output
4. At the end, download the model files

What You'll Learn:
- Data exploration (EDA)
- Data preprocessing (scaling, encoding)
- Model training (multiple algorithms)
- Model evaluation (metrics & visualization)
- SHAP explanations
- Saving models for production
"""

# ============================================================================
# CELL 1: Install Required Libraries
# ============================================================================
# Run this first!

!pip install pandas numpy scikit-learn xgboost matplotlib seaborn shap plotly -q

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, roc_curve, auc
)
import xgboost as xgb
import matplotlib.pyplot as plt
import seaborn as sns
import shap
import json
import pickle
import warnings
warnings.filterwarnings('ignore')

print("✅ All libraries installed successfully!")


# ============================================================================
# CELL 2: Load Data
# ============================================================================
# Upload your CSV file or use this code to create sample data

# Option A: Create sample data (if you don't have a dataset yet)
# Uncomment this if you want to test with sample data

data = {
    'age': [45, 52, 38, 67, 41, 58, 35, 61, 47, 55] * 4,  # Repeat for more samples
    'gender': ['M', 'F', 'M', 'M', 'F', 'M', 'F', 'M', 'F', 'M'] * 4,
    'glucose': [95, 145, 105, 160, 110, 155, 98, 168, 125, 150] * 4,
    'bmi': [24.5, 28.2, 25.0, 31.5, 26.8, 29.0, 23.5, 30.2, 27.4, 28.8] * 4,
    'blood_pressure_systolic': [120, 135, 125, 150, 128, 142, 118, 148, 132, 138] * 4,
    'blood_pressure_diastolic': [80, 85, 82, 95, 84, 88, 78, 92, 86, 87] * 4,
    'cholesterol': [180, 220, 190, 250, 185, 230, 170, 255, 200, 225] * 4,
    'smoking_status': [0, 1, 0, 1, 0, 1, 0, 1, 0, 1] * 4,
    'exercise_frequency': [5, 2, 4, 1, 3, 2, 5, 1, 3, 2] * 4,
}

df = pd.DataFrame(data)

# Add target variable (risk: 0 = low, 1 = high)
df['target'] = ((df['age'] > 55) & (df['glucose'] > 130) | 
                (df['bmi'] > 28)).astype(int)

print(f"✅ Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
print(f"\nFirst few rows:")
print(df.head())
print(f"\nData types:\n{df.dtypes}")
print(f"\nMissing values:\n{df.isnull().sum()}")


# ============================================================================
# CELL 3: Exploratory Data Analysis (EDA)
# ============================================================================
# Understand your data before building models

print("=" * 60)
print("EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# Statistical summary
print("\n📊 Statistical Summary:")
print(df.describe())

# Target variable distribution
print(f"\n🎯 Target Distribution:")
print(df['target'].value_counts())
print(f"Risk Rate: {df['target'].mean():.2%}")

# Visualizations
fig, axes = plt.subplots(2, 2, figsize=(12, 8))

# Age distribution
axes[0, 0].hist(df['age'], bins=20, color='skyblue', edgecolor='black')
axes[0, 0].set_title('Age Distribution')
axes[0, 0].set_xlabel('Age')

# Glucose distribution
axes[0, 1].hist(df['glucose'], bins=20, color='lightcoral', edgecolor='black')
axes[0, 1].set_title('Glucose Distribution')
axes[0, 1].set_xlabel('Glucose Level')

# BMI distribution
axes[1, 0].hist(df['bmi'], bins=20, color='lightgreen', edgecolor='black')
axes[1, 0].set_title('BMI Distribution')
axes[1, 0].set_xlabel('BMI')

# Target distribution
df['target'].value_counts().plot(kind='bar', ax=axes[1, 1], color=['green', 'red'])
axes[1, 1].set_title('Risk Distribution')
axes[1, 1].set_ylabel('Count')
axes[1, 1].set_xticklabels(['Low Risk (0)', 'High Risk (1)'], rotation=0)

plt.tight_layout()
plt.show()

print("✅ EDA completed!")


# ============================================================================
# CELL 4: Data Preprocessing
# ============================================================================
# This is CRUCIAL! Models need clean, normalized data

print("=" * 60)
print("DATA PREPROCESSING")
print("=" * 60)

# Create a copy for preprocessing
df_processed = df.copy()

# Step 1: Handle categorical variables (encode gender)
print("\n1️⃣ Encoding Categorical Variables...")
label_encoder = LabelEncoder()
df_processed['gender'] = label_encoder.fit_transform(df_processed['gender'])
print(f"   Gender encoded: {dict(zip(label_encoder.classes_, label_encoder.transform(label_encoder.classes_)))}")

# Step 2: Separate features (X) and target (y)
print("\n2️⃣ Separating Features and Target...")
X = df_processed.drop(['target'], axis=1)
y = df_processed['target']
print(f"   Features shape: {X.shape}")
print(f"   Target shape: {y.shape}")

# Step 3: Train-test split (80% train, 20% test)
print("\n3️⃣ Splitting Data (80% train, 20% test)...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"   Training set: {X_train.shape}")
print(f"   Test set: {X_test.shape}")
print(f"   Train class distribution:\n{pd.Series(y_train).value_counts()}")

# Step 4: Normalize numerical features
print("\n4️⃣ Scaling Features...")
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Convert back to DataFrame for easier handling
X_train_scaled_df = pd.DataFrame(X_train_scaled, columns=X.columns)
X_test_scaled_df = pd.DataFrame(X_test_scaled, columns=X.columns)

print(f"   ✅ Features scaled (mean=0, std=1)")
print(f"   Feature names: {list(X.columns)}")

print("\n✅ Preprocessing completed!")


# ============================================================================
# CELL 5: Model 1 - Logistic Regression
# ============================================================================
# Simple baseline model

print("=" * 60)
print("MODEL 1: LOGISTIC REGRESSION")
print("=" * 60)

# Train
lr_model = LogisticRegression(max_iter=1000, random_state=42)
lr_model.fit(X_train_scaled, y_train)

# Predict
y_pred_lr = lr_model.predict(X_test_scaled)
y_pred_proba_lr = lr_model.predict_proba(X_test_scaled)[:, 1]

# Evaluate
print("\n📊 Logistic Regression Performance:")
print(f"Accuracy:  {accuracy_score(y_test, y_pred_lr):.4f}")
print(f"Precision: {precision_score(y_test, y_pred_lr):.4f}")
print(f"Recall:    {recall_score(y_test, y_pred_lr):.4f}")
print(f"F1-Score:  {f1_score(y_test, y_pred_lr):.4f}")
print(f"ROC-AUC:   {roc_auc_score(y_test, y_pred_proba_lr):.4f}")

print("\n✅ Logistic Regression trained!")


# ============================================================================
# CELL 6: Model 2 - Random Forest
# ============================================================================
# More complex ensemble model

print("=" * 60)
print("MODEL 2: RANDOM FOREST")
print("=" * 60)

# Train (note: Random Forest doesn't need scaling, but we use it anyway)
rf_model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)
rf_model.fit(X_train_scaled, y_train)

# Predict
y_pred_rf = rf_model.predict(X_test_scaled)
y_pred_proba_rf = rf_model.predict_proba(X_test_scaled)[:, 1]

# Evaluate
print("\n📊 Random Forest Performance:")
print(f"Accuracy:  {accuracy_score(y_test, y_pred_rf):.4f}")
print(f"Precision: {precision_score(y_test, y_pred_rf):.4f}")
print(f"Recall:    {recall_score(y_test, y_pred_rf):.4f}")
print(f"F1-Score:  {f1_score(y_test, y_pred_rf):.4f}")
print(f"ROC-AUC:   {roc_auc_score(y_test, y_pred_proba_rf):.4f}")

# Feature importance
print("\n🎯 Top 5 Important Features:")
feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': rf_model.feature_importances_
}).sort_values('importance', ascending=False)
print(feature_importance.head())

print("\n✅ Random Forest trained!")


# ============================================================================
# CELL 7: Model 3 - XGBoost
# ============================================================================
# State-of-the-art gradient boosting

print("=" * 60)
print("MODEL 3: XGBOOST")
print("=" * 60)

# Train
xgb_model = xgb.XGBClassifier(
    n_estimators=100,
    max_depth=5,
    learning_rate=0.1,
    random_state=42,
    eval_metric='logloss'
)
xgb_model.fit(X_train_scaled, y_train)

# Predict
y_pred_xgb = xgb_model.predict(X_test_scaled)
y_pred_proba_xgb = xgb_model.predict_proba(X_test_scaled)[:, 1]

# Evaluate
print("\n📊 XGBoost Performance:")
print(f"Accuracy:  {accuracy_score(y_test, y_pred_xgb):.4f}")
print(f"Precision: {precision_score(y_test, y_pred_xgb):.4f}")
print(f"Recall:    {recall_score(y_test, y_pred_xgb):.4f}")
print(f"F1-Score:  {f1_score(y_test, y_pred_xgb):.4f}")
print(f"ROC-AUC:   {roc_auc_score(y_test, y_pred_proba_xgb):.4f}")

print("\n✅ XGBoost trained!")


# ============================================================================
# CELL 8: Model Comparison
# ============================================================================

print("=" * 60)
print("MODEL COMPARISON")
print("=" * 60)

comparison = pd.DataFrame({
    'Model': ['Logistic Regression', 'Random Forest', 'XGBoost'],
    'Accuracy': [
        accuracy_score(y_test, y_pred_lr),
        accuracy_score(y_test, y_pred_rf),
        accuracy_score(y_test, y_pred_xgb)
    ],
    'Precision': [
        precision_score(y_test, y_pred_lr),
        precision_score(y_test, y_pred_rf),
        precision_score(y_test, y_pred_xgb)
    ],
    'Recall': [
        recall_score(y_test, y_pred_lr),
        recall_score(y_test, y_pred_rf),
        recall_score(y_test, y_pred_xgb)
    ],
    'F1-Score': [
        f1_score(y_test, y_pred_lr),
        f1_score(y_test, y_pred_rf),
        f1_score(y_test, y_pred_xgb)
    ],
    'ROC-AUC': [
        roc_auc_score(y_test, y_pred_proba_lr),
        roc_auc_score(y_test, y_pred_proba_rf),
        roc_auc_score(y_test, y_pred_proba_xgb)
    ]
})

print("\n" + comparison.to_string(index=False))

best_model_idx = comparison['ROC-AUC'].idxmax()
best_model_name = comparison.loc[best_model_idx, 'Model']
print(f"\n🏆 Best Model: {best_model_name}")

# Select best model for SHAP
best_model = [lr_model, rf_model, xgb_model][best_model_idx]
y_pred_proba_best = [y_pred_proba_lr, y_pred_proba_rf, y_pred_proba_xgb][best_model_idx]


# ============================================================================
# CELL 9: SHAP Explainability
# ============================================================================
# Understand WHY the model makes predictions

print("=" * 60)
print("SHAP EXPLAINABILITY")
print("=" * 60)

# Create SHAP explainer
print("\n🔍 Creating SHAP Explainer...")
if best_model_idx == 0:  # Logistic Regression
    explainer = shap.LinearExplainer(best_model, X_train_scaled_df)
else:  # Tree-based models
    explainer = shap.TreeExplainer(best_model)

# Calculate SHAP values
shap_values = explainer.shap_values(X_test_scaled_df)

# Handle binary classification
if isinstance(shap_values, list):
    shap_values = shap_values[1]  # Use positive class

print("✅ SHAP values calculated!")

# Summary plot
print("\n📊 Generating SHAP Summary Plot...")
plt.figure(figsize=(10, 6))
shap.summary_plot(shap_values, X_test_scaled_df, show=False)
plt.tight_layout()
plt.show()

# Force plot for first sample
print("\n📊 SHAP Force Plot (First Sample)...")
shap.force_plot(
    explainer.expected_value if best_model_idx != 1 else explainer.expected_value[1],
    shap_values[0],
    X_test_scaled_df.iloc[0],
    matplotlib=True
)
plt.tight_layout()
plt.show()

print("✅ SHAP visualizations completed!")


# ============================================================================
# CELL 10: Prepare SHAP Data for Backend
# ============================================================================
# Convert SHAP values to JSON format for API

print("=" * 60)
print("PREPARE SHAP DATA FOR BACKEND")
print("=" * 60)

# Select a sample for demonstration
sample_idx = 0
sample_data = X_test_scaled_df.iloc[sample_idx].to_dict()
sample_shap = shap_values[sample_idx].tolist()

# Create structured output
shap_explanation = {
    'sample_index': int(sample_idx),
    'prediction': float(best_model.predict(X_test_scaled_df.iloc[[sample_idx]])[0]),
    'prediction_proba': float(best_model.predict_proba(X_test_scaled_df.iloc[[sample_idx]])[0, 1]),
    'base_value': float(explainer.expected_value if best_model_idx != 1 else explainer.expected_value[1]),
    'features': list(X.columns),
    'shap_values': sample_shap,
    'feature_values': sample_data,
    'feature_contributions': [
        {
            'feature': feat,
            'value': float(sample_data[feat]),
            'shap_value': float(sample_shap[i]),
            'contribution_direction': 'increases' if sample_shap[i] > 0 else 'decreases'
        }
        for i, feat in enumerate(X.columns)
    ]
}

# Sort by absolute SHAP value
shap_explanation['top_features'] = sorted(
    shap_explanation['feature_contributions'],
    key=lambda x: abs(x['shap_value']),
    reverse=True
)[:5]

print("\n📊 SHAP Explanation (JSON):")
print(json.dumps(shap_explanation, indent=2)[:500] + "...")

print("\n✅ SHAP data prepared!")


# ============================================================================
# CELL 11: Save Models for Production
# ============================================================================
# This is CRITICAL - these files go into the backend Docker container

print("=" * 60)
print("SAVE MODELS FOR PRODUCTION")
print("=" * 60)

# Create artifacts dictionary with preprocessing info
artifacts = {
    'model': best_model,
    'scaler': scaler,
    'feature_names': list(X.columns),
    'model_name': best_model_name,
    'model_performance': {
        'accuracy': float(accuracy_score(y_test, best_model.predict(X_test_scaled))),
        'precision': float(precision_score(y_test, best_model.predict(X_test_scaled))),
        'recall': float(recall_score(y_test, best_model.predict(X_test_scaled))),
        'f1_score': float(f1_score(y_test, best_model.predict(X_test_scaled))),
        'roc_auc': float(roc_auc_score(y_test, y_pred_proba_best))
    },
    'training_samples': X_train_scaled_df.to_dict('records'),
    'explainer': explainer
}

# Save as pickle files
print("\n💾 Saving Models...")

with open('model.pkl', 'wb') as f:
    pickle.dump(best_model, f)
    print("   ✅ model.pkl saved")

with open('preprocess.pkl', 'wb') as f:
    pickle.dump({'scaler': scaler, 'feature_names': list(X.columns)}, f)
    print("   ✅ preprocess.pkl saved")

with open('explainer.pkl', 'wb') as f:
    pickle.dump(explainer, f)
    print("   ✅ explainer.pkl saved")

# Save metrics as JSON
metrics = {
    'model_name': best_model_name,
    'metrics': artifacts['model_performance'],
    'features': list(X.columns),
    'shap_explanation_sample': shap_explanation
}

with open('metrics.json', 'w') as f:
    json.dump(metrics, f, indent=2)
    print("   ✅ metrics.json saved")

print("\n📁 Files Ready for Download:")
print("   1. model.pkl - Trained ML model")
print("   2. preprocess.pkl - Preprocessing pipeline (scaler + feature names)")
print("   3. explainer.pkl - SHAP explainer")
print("   4. metrics.json - Model performance & sample explanation")

print("\n✅ All models saved successfully!")


# ============================================================================
# CELL 12: Download Files
# ============================================================================
# In Google Colab, run this to download files

print("=" * 60)
print("DOWNLOAD FILES FROM COLAB")
print("=" * 60)

from google.colab import files

print("\n📥 Downloading files...")
print("   Click the download button when it appears\n")

files.download('model.pkl')
files.download('preprocess.pkl')
files.download('explainer.pkl')
files.download('metrics.json')

print("✅ Files downloaded! Put them in: backend/models/")


# ============================================================================
# END OF COLAB NOTEBOOK
# ============================================================================
"""
SUMMARY OF WHAT YOU DID:
========================

1. ✅ Loaded and explored data
2. ✅ Preprocessed features (encoding, scaling)
3. ✅ Trained 3 models (Logistic Regression, Random Forest, XGBoost)
4. ✅ Evaluated models with multiple metrics
5. ✅ Generated SHAP explanations
6. ✅ Saved models for production

NEXT STEPS:
===========

1. Download the 4 files:
   - model.pkl
   - preprocess.pkl
   - explainer.pkl
   - metrics.json

2. Create folders in your project:
   mkdir -p backend/models
   mkdir -p backend/app

3. Move the files to backend/models/

4. Go to STEP 2: Build FastAPI Backend (see LEARNING_GUIDE.md)

IMPORTANT LEARNINGS:
====================

• Data preprocessing is 80% of the work
• Always split train/test data
• Always scale numerical features
• Train multiple models to find the best
• SHAP explains model predictions
• Save models as pickle for production
"""
