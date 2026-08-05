# Module 2 — Analytics Pipeline (Titanic)

One cohesive pipeline: load the Titanic dataset once (via `sns.load_dataset("titanic")`,
cached to `titanic.csv`), profile and clean it once, then build the full EDA story
followed by a classification + regression modeling pipeline on that same cleaned data.

## Install & run

```bash
pip install pandas seaborn scikit-learn imbalanced-learn joblib matplotlib
jupyter notebook analytics.ipynb
```

Run all cells top to bottom. `sns.load_dataset` needs network access the first
time (it fetches from seaborn's data repo and caches locally); every run after
that reuses the cache. `titanic.csv` is committed here as an offline fallback —
the notebook works identically if you swap the load for `pd.read_csv("titanic.csv")`.

This notebook was executed end-to-end in the environment that produced this
repo; the committed `.ipynb` has real outputs, not placeholders.

## Missing-value handling

| Column | % missing | Strategy | Why |
|---|---|---|---|
| `deck` | 77.2% | Dropped column | Too sparse for reliable imputation |
| `embarked`, `embark_town` | 0.22% | Dropped rows | Under the 5% threshold |
| `age` | 19.9% | Median imputation | 5–30% range → impute |

## Key findings

- **Outliers (IQR rule)**: 65 in `age`, 114 in `fare`.
- **`fare` distribution**: mean (32.10) > median (14.45) > mode (8.05) → **right-skewed**.
- **Strongest correlations** among `survived, pclass, age, sibsp, parch, fare`:
  `fare`↔`pclass` (−0.55) and `parch`↔`sibsp` (0.41).
- **Survival rate**: women and 1st-class passengers survived at substantially
  higher rates than men and 3rd-class passengers; the effect compounds when
  looking at sex and class together (see notebook heatmap + 4 multivariate charts
  for the full story, each with a written interpretation).

## A leakage fix worth flagging

The dataset's `alive` column is a plain-text restatement of the target
(`survived`: yes/no). An earlier draft of this pipeline included `alive` as a
categorical feature, which let every classifier read the answer straight off
that column and produced meaningless ~1.0 accuracy/AUC across the board. This
version explicitly drops `alive` (and the two exploratory standardized columns
`age_standardization`/`fare_standardization`) before preprocessing, both for the
classification split and the regression split. Post-fix, the classifiers report
realistic 79–83% accuracy — see the comparison table below.

## Model comparison (test set)

| Model | Accuracy | Precision (class 1) | Recall (class 1) | F1 (class 1) | AUC |
|---|---|---|---|---|---|
| Logistic Regression (baseline) | 0.8146 | 0.7966 | 0.6912 | 0.7402 | 0.8686 |
| Logistic Regression (`class_weight='balanced'`) | 0.8315 | 0.7794 | 0.7794 | 0.7794 | 0.8678 |
| Logistic Regression (SMOTE) | 0.8202 | 0.7812 | 0.7353 | 0.7576 | 0.8684 |
| Decision Tree | 0.8034 | 0.7538 | 0.7206 | 0.7368 | 0.7814 |
| Random Forest (tuned) | 0.7921 | 0.7627 | 0.6618 | 0.7087 | 0.8171 |

**GridSearchCV** best Random Forest params: `max_depth=10, max_features='sqrt', n_estimators=300`
(OOB score 0.817).

| Regression (predicting `fare`) | MAE | RMSE | R² | Adjusted R² |
|---|---|---|---|---|
| Linear Regression | 18.39 | 41.36 | 0.359 | 0.268 |

Regression metrics and classification metrics are reported in separate tables —
they're on different scales and aren't directly comparable.

## Recommendation

**Logistic Regression with `class_weight='balanced'`** is the model to deploy:
best accuracy (83.2%) and F1 (0.78) of the group, AUC (0.868) essentially tied
with the best of the three, and as a linear model it's simpler and cheaper to
maintain than the tree-based alternatives — with no real edge from Random
Forest or the single Decision Tree to justify their added complexity here.

## Artifacts

- `titanic.csv` — the one committed offline fallback for the raw dataset.
- `titanic_classification_pipeline.joblib` — full fitted `Pipeline` (preprocessing
  ColumnTransformer + tuned Random Forest), usable end-to-end on raw input.
- `titanic_regression_pipeline.joblib` — full fitted `Pipeline` (preprocessing +
  linear regression), usable end-to-end on raw input.
- Both are reloaded with `joblib.load(...)` and re-predicted on raw sampled rows
  at the end of the notebook to confirm they work standalone.
