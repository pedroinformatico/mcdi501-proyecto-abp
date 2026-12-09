"""Permutaciones y bootstrap para las validaciones de S1."""

from __future__ import annotations

import numpy as np
import pandas as pd


def permutation_mean_difference(values: pd.Series, groups: pd.Series, iterations: int, seed: int) -> dict:
    data = pd.DataFrame({"value": values, "group": groups}).dropna()
    observed = data.loc[data.group == 1, "value"].mean() - data.loc[data.group == 0, "value"].mean()
    x = data.value.to_numpy(float)
    n1 = int((data.group == 1).sum())
    rng = np.random.default_rng(seed)
    null = np.empty(iterations)
    for i in range(iterations):
        shuffled = rng.permutation(x)
        null[i] = shuffled[:n1].mean() - shuffled[n1:].mean()
    p_value = (np.count_nonzero(np.abs(null) >= abs(observed)) + 1) / (iterations + 1)
    return {"observed": float(observed), "p_value": float(p_value), "null": null,
            "iterations": iterations, "n_group_1": n1, "n_group_0": len(x) - n1}


def permutation_chi_square(table: pd.DataFrame, iterations: int, seed: int) -> dict:
    """Permuta el desenlace binario, preservando los márgenes de la tabla 2x2."""
    data = table.dropna().copy()
    left = data.iloc[:, 0].to_numpy(dtype=int)
    right = data.iloc[:, 1].to_numpy(dtype=int)
    if not (np.isin(left, [0, 1]).all() and np.isin(right, [0, 1]).all()):
        raise ValueError("La prueba de permutación requiere dos variables binarias 0/1")
    n = len(left)
    row1, col1 = int(left.sum()), int(right.sum())
    row0, col0 = n - row1, n - col1
    denominator = row1 * row0 * col1 * col0
    if denominator == 0:
        raise ValueError("Cada variable debe contener ambos niveles en el estrato")

    def chi_square(n11: int) -> float:
        # Equivale a scipy.stats.chi2_contingency(..., correction=False).
        return n * (n * n11 - row1 * col1) ** 2 / denominator

    observed = chi_square(int(np.dot(left, right)))
    rng = np.random.default_rng(seed)
    null = np.empty(iterations)
    for i in range(iterations):
        null[i] = chi_square(int(np.dot(left, rng.permutation(right))))
    p_value = (np.count_nonzero(null >= observed) + 1) / (iterations + 1)
    return {"observed": float(observed), "p_value": float(p_value), "null": null,
            "iterations": iterations}


def bootstrap_correlation(x: pd.Series, y: pd.Series, iterations: int, seed: int) -> dict:
    data = pd.DataFrame({"x": x, "y": y}).dropna()
    if len(data) < 3 or data.x.nunique() < 2 or data.y.nunique() < 2:
        raise ValueError("La correlación requiere al menos tres pares y variación en ambas variables")
    observed = float(data.x.corr(data.y))
    rng = np.random.default_rng(seed)
    n = len(data)
    boot = np.empty(iterations)
    x_values, y_values = data.x.to_numpy(float), data.y.to_numpy(float)
    for i in range(iterations):
        # Una remuestra degenerada (varianza cero) no define Pearson: se repite.
        while True:
            idx = rng.integers(0, n, n)
            if np.ptp(x_values[idx]) > 0 and np.ptp(y_values[idx]) > 0:
                boot[i] = np.corrcoef(x_values[idx], y_values[idx])[0, 1]
                break
    return {"r": observed, "low": float(np.quantile(boot, 0.025)),
            "high": float(np.quantile(boot, 0.975)), "bootstrap": boot,
            "n": n, "iterations": iterations}
