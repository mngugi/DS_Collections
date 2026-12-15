"""Offline demonstration: a corrupted training observation can distort a fit."""
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

# Clean relationship: marks = 10 * hours + 10
X_clean = np.array([[1], [2], [3], [4], [5], [6], [7], [8]], dtype=float)
y_clean = 10 * X_clean.ravel() + 10

# Hold-out observations are never used for fitting.
X_test = np.array([[2.5], [4.5], [6.5]], dtype=float)
y_test = 10 * X_test.ravel() + 10

clean_model = LinearRegression().fit(X_clean, y_clean)

# Simulate one corrupted training label.
X_poisoned = np.vstack([X_clean, [[8]]])
y_poisoned = np.append(y_clean, [300])  # expected value at 8 hours is 90

poisoned_model = LinearRegression().fit(X_poisoned, y_poisoned)

for label, fitted_model in (
    ("Clean model", clean_model),
    ("Model trained with poisoned observation", poisoned_model),
):
    predictions = fitted_model.predict(X_test)
    print(f"\n{label}")
    print(f"Intercept: {fitted_model.intercept_:.2f}")
    print(f"Slope: {fitted_model.coef_[0]:.2f}")
    print(f"Hold-out MAE: {mean_absolute_error(y_test, predictions):.2f}")
    print("Predictions:", np.round(predictions, 2))

print("\nCompare the clean and poisoned models.")
print("This is a controlled demonstration, not proof that every outlier is poisoning.")
