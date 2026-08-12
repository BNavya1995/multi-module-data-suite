# Module 2 — Analytics Pipeline (Titanic Classification & Regression)

## Overview

A production-grade machine learning pipeline demonstrating the full analytical workflow:

1. **Data Profiling**: Missingness analysis, outlier detection, distribution examination
2. **Data Cleaning**: Strategic imputation, row dropping, duplicate handling
3. **Exploratory Data Analysis (EDA)**: Correlation analysis, multivariate insights, survival patterns
4. **Classification Modeling**: Compare Logistic Regression, Decision Trees, and Random Forest
5. **Regression Modeling**: Predict fare prices with Linear Regression
6. **Serialization**: Export trained pipelines for inference

**One Dataset, One Clean, Multiple Analyses**: Load the Titanic dataset once, clean it once, then branch into both classification and regression tasks on the same cleaned data.

## Quick Start

### Installation

```bash
pip install pandas seaborn scikit-learn imbalanced-learn joblib matplotlib numpy
```

### Run

Two notebooks with complementary analyses:

```bash
# Exploratory Data Analysis (EDA)
jupyter notebook 01_eda.ipynb

# Model Training & Evaluation
jupyter notebook 02_modeling.ipynb
```

Both notebooks were executed end-to-end in the development environment; committed `.ipynb` files contain real outputs (not placeholders).

### Data Source

- **Primary**: `sns.load_dataset("titanic")` (Seaborn data repo, requires internet on first run)
- **Offline Fallback**: `titanic.csv` (committed to repo for local development)
- **Network Behavior**: First run fetches from Seaborn and caches locally; subsequent runs reuse cache

## Data Cleaning Strategy

### Missing Value Handling

| Column | % Missing | Strategy | Rationale |
|---|---|---|---|
| `deck` | 77.2% | **Drop column** | Too sparse (>50% missing) for reliable imputation; risk of artificial patterns |
| `embarked`, `embark_town` | 0.22% | **Drop rows** | Below 5% threshold; removing rows acceptable for small missingness |
| `age` | 19.9% | **Median imputation** | 5–30% range is imputable; median is robust to outliers and skew |
| `survived` | 0% | **Keep as target** | Primary outcome variable, no missing values |

### Leakage Prevention (Critical!)

**Issue**: The original dataset includes a `alive` column that is a direct restatement of the target (`survived`). Including `alive` as a feature causes data leakage, leading to unrealistic ~1.0 accuracy.

**Solution**: Explicitly drop `alive` (and exploratory scaling columns `age_standardization`, `fare_standardization`) before ANY preprocessing or model training.

**Impact**: Post-fix, classifiers report realistic 79–83% accuracy (vs. false ~100% before the fix).

## Key Findings from EDA

### Outliers
- **Age**: 65 outliers (IQR rule, Q1=20, Q3=38, lower bound=-5 clamped to 0, upper bound=65+)
- **Fare**: 114 outliers (IQR rule, Q1=7.91, Q3=31, upper bound=67+)

### Distributions
- **Fare**: **Right-skewed** with mean (32.10) > median (14.45) > mode (8.05)
  - Explains why many passengers paid low fares; few paid very high fares
  - Impacts regression modeling (linear assumption may not hold well)
- **Age**: Roughly normal with slight right skew; median ~28
- **Survived**: Binary target, 38.2% positive class (imbalanced)

### Correlations
| Pair | Correlation | Interpretation |
|---|---|---|
| `fare` ↔ `pclass` | −0.55 | 1st class paid more; strong class-fare linkage |
| `parch` ↔ `sibsp` | +0.41 | Family size components correlated (traveling together) |
| `age` ↔ `survived` | −0.08 | Weak: younger passengers slightly more likely to survive |
| `pclass` ↔ `survived` | −0.54 | Strong: 1st-class passengers much more likely to survive |
| `sex` ↔ `survived` | +0.54 | Strong: females much more likely to survive |

### Survival Patterns (Multivariate Analysis)

**By Gender**:
- Female survival: ~74% (most survived)
- Male survival: ~19% (most did not survive)
- "Women and children first" evacuation protocol evident

**By Class**:
- 1st class: ~63% survived
- 2nd class: ~47% survived
- 3rd class: ~24% survived
- Systemic class-based inequity in evacuation

**By Class + Gender** (Combined Effect):
- 1st-class female: ~97% (nearly all survived)
- 1st-class male: ~37% (minority survived)
- 3rd-class female: ~50% (gender effect weakened by class)
- 3rd-class male: ~16% (worst outcomes)

**Interpretation**: Sex had the strongest effect on survival ("women first"), followed by class (resource access, deck location). The effects compound; being female 1st-class was nearly guaranteed survival, while being male 3rd-class was nearly guaranteed not to survive.

## Model Training Details

### Classification Task (Predicting `survived`)

**Data Split**: 80% train, 20% test (stratified by target to preserve class balance)

**Preprocessing Pipeline**:
1. Numeric features (`age`, `fare`, `parch`, `sibsp`): StandardScaler
2. Categorical features (`sex`, `pclass`): OneHotEncoder
3. Columns `alive`, `age_standardization`, `fare_standardization`: Explicitly dropped (leakage prevention)

**Models Trained**:
- Logistic Regression (baseline, L2 regularization)
- Logistic Regression with `class_weight='balanced'` (handle imbalanced classes)
- Logistic Regression with SMOTE (Synthetic Minority Over-sampling Technique)
- Decision Tree (max_depth=5, random_state=42)
- Random Forest with GridSearchCV (hyperparameter tuning)

**Best Random Forest Hyperparameters** (GridSearchCV):
- `n_estimators`: 300
- `max_depth`: 10
- `max_features`: 'sqrt'
- OOB Score: 0.817

### Regression Task (Predicting `fare`)

**Data Split**: 80% train, 20% test

**Preprocessing**: Same as classification (numeric scaling, categorical encoding, leakage drops)

**Model**: Linear Regression (baseline)

**Note**: Regression on `fare` is secondary to classification in this project; Linear Regression chosen for simplicity and interpretability.

## Results

### Classification Performance (Test Set)

| Model | Accuracy | Precision | Recall | F1 | AUC | Notes |
|---|---|---|---|---|---|---|
| Logistic Regression (baseline) | 81.5% | 0.797 | 0.691 | 0.740 | 0.869 | Solid baseline |
| **LR (balanced)** | **83.2%** | **0.779** | **0.779** | **0.779** | 0.868 | **✓ RECOMMENDED** |
| LR (SMOTE) | 82.0% | 0.781 | 0.735 | 0.758 | 0.868 | Close to balanced |
| Decision Tree | 80.3% | 0.754 | 0.721 | 0.737 | 0.781 | Overfits easily |
| Random Forest (tuned) | 79.2% | 0.763 | 0.662 | 0.709 | 0.817 | Underfits for this task |

**Why Logistic Regression with `class_weight='balanced'` is recommended**:
- ✅ Highest accuracy (83.2%) and F1 (0.779)
- ✅ Balanced precision/recall (both 0.779) — good for imbalanced data
- ✅ AUC near-tied with baseline (0.868 vs. 0.869) — excellent discrimination
- ✅ Linear model: simpler, cheaper to deploy, easier to debug
- ✅ No meaningful accuracy edge from tree-based alternatives

### Regression Performance (Predicting `fare`)

| Metric | Value | Interpretation |
|---|---|---|
| **MAE** (Mean Absolute Error) | 18.39 GBP | Average prediction off by ~£18 |
| **RMSE** (Root Mean Squared Error) | 41.36 GBP | Penalizes large errors; higher due to outliers |
| **R²** (Coefficient of Determination) | 0.359 | Model explains 35.9% of fare variance |
| **Adjusted R²** | 0.268 | 26.8% after penalizing for feature count |

**Interpretation**: 
- Moderate predictive power; many factors (negotiated prices, group discounts, booking timing) not captured in available features
- Fare distribution is right-skewed; Linear Regression assumes normality (log transform might help)
- Regression on `fare` is secondary to classification; focus is on survival prediction

## Artifacts

| File | Type | Purpose | Size | Last Serialized |
|---|---|---|---|---|
| `titanic.csv` | Dataset | Offline fallback for raw data (891 rows × 15 columns) | ~61 KB | 2026-08-13 |
| `titanic_classification_pipeline.joblib` | Pipeline | Full fitted classifier with preprocessing (LR + balanced weights) | ~15 KB | 2026-08-13 |
| `titanic_regression_pipeline.joblib` | Pipeline | Full fitted regressor with preprocessing (Linear Regression) | ~12 KB | 2026-08-13 |
| `01_eda.ipynb` | Notebook | Exploratory analysis, profiling, visualization, survival insights | ~2 MB | 2026-08-13 |
| `02_modeling.ipynb` | Notebook | Model training, hyperparameter tuning, evaluation, serialization | ~3 MB | 2026-08-13 |

### Using Serialized Pipelines

**Load and predict on new data**:

```python
import joblib
import pandas as pd

# Load the trained pipeline
clf_pipeline = joblib.load('titanic_classification_pipeline.joblib')

# New data (must have same features as training data, minus target)
new_passenger = pd.DataFrame({
    'pclass': [1],
    'sex': ['female'],
    'age': [25.0],
    'sibsp': [1],
    'parch': [0],
    'fare': [71.2833]
})

# Predict
prediction = clf_pipeline.predict(new_passenger)  # [1] = survived
proba = clf_pipeline.predict_proba(new_passenger)  # [[0.03, 0.97]]
print(f"Survived: {prediction[0]}, Probability: {proba[0][1]:.2%}")
# Output: Survived: 1, Probability: 97%
```

**Why joblib?**
- Handles scikit-learn pipelines (ColumnTransformer + estimator) natively
- Preserves all fitted parameters, encoders, and scaler statistics
- Faster than pickle for large NumPy arrays
- Industry standard for ML model serialization

## Common Workflows

### Regenerate Pipelines

```bash
jupyter notebook 02_modeling.ipynb
# Runs GridSearchCV, trains all models, serializes best pipelines to .joblib
```

### Evaluate on New Data

```python
# Load and re-evaluate on custom test set
test_df = pd.read_csv('new_passengers.csv')
model = joblib.load('titanic_classification_pipeline.joblib')
test_predictions = model.predict(test_df.drop('survived', axis=1))
from sklearn.metrics import accuracy_score, classification_report
print(accuracy_score(test_df['survived'], test_predictions))
print(classification_report(test_df['survived'], test_predictions))
```

### Inspect Preprocessing

```python
model = joblib.load('titanic_classification_pipeline.joblib')
preprocessor = model.named_steps['preprocessor']
print(preprocessor.named_transformers_['num'].get_feature_names_out())  # Numeric columns
print(preprocessor.named_transformers_['cat'].categories_)  # Categorical levels
```

## Troubleshooting

| Issue | Cause | Solution |
|---|---|---|
| `ModuleNotFoundError: No module named 'sklearn'` | Missing scikit-learn | `pip install scikit-learn` |
| `ConnectionError` when loading Titanic | No internet for Seaborn cache | Use offline `titanic.csv` fallback |
| Predictions fail on new data | Feature mismatch (different columns) | Ensure input has same columns as training |
| `UnboundLocalError` in notebook | Cell execution out of order | Run all cells top-to-bottom |
| AUC showing as very low (~0.5) | Class labels inverted (0 vs. 1) | Verify target encoding; 1 = survived, 0 = not |

## Next Steps

1. **Deploy Classification Model**: Package `titanic_classification_pipeline.joblib` in a Flask/FastAPI service
2. **Add Feature Engineering**: Interaction terms (e.g., `age * pclass`), polynomial features
3. **Ensemble Methods**: Stack Logistic Regression with Random Forest and Gradient Boosting
4. **Hyperparameter Tuning**: Expand GridSearchCV search space (more learning rates, regularization strengths)
5. **Cross-validation**: K-fold CV instead of single train/test split for more robust evaluation
6. **Threshold Tuning**: Adjust classification threshold based on business costs (cost of false positives vs. false negatives)
7. **Feature Importance**: SHAP values or permutation importance to explain predictions
8. **Regression Improvements**: Log-transform `fare`, add interaction terms, try Ridge/Lasso regression
