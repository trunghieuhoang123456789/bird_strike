"""Step 6: how likely is damage at a given strike energy?

The model is deliberately simple: a logistic regression (an S-shaped curve) on log10(energy).

    P(damage) = 1 / (1 + exp(-(a + b * log10(E))))

Two numbers, a and b, describe the whole curve. From them we can read off "the energy at which half of
all strikes cause damage": E50 = 10 ** (-a / b).
Model B adds the phase of flight and whether the aircraft was above 500 ft, to ask whether climb is riskier
only because the energy is higher.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import cross_val_predict

PHASES_B = ["Approach", "Climb", "Landing Roll", "Take-Off Run"]   # the four phases with 800+ usable strikes
E_FLOOR_KJ = 1e-3                                                   # avoid log10(0)


class EnergyCurve:
    """Model A: P(outcome) from log10(E) only. Small wrapper so the app and the notebooks read clearly."""

    def __init__(self, outcome: str = "damaged"):
        self.outcome = outcome
        self.lr = LogisticRegression(C=1e6)          # C large = almost no penalty: the plain textbook fit

    @staticmethod
    def _x(energy_kj) -> np.ndarray:
        return np.log10(np.clip(np.asarray(energy_kj, dtype=float), E_FLOOR_KJ, None)).reshape(-1, 1)

    def fit(self, u: pd.DataFrame) -> "EnergyCurve":
        self.lr.fit(self._x(u.E_kJ), u[self.outcome].astype(int))
        self.n = len(u)
        return self

    @property
    def a(self) -> float:
        return float(self.lr.intercept_[0])

    @property
    def b(self) -> float:
        return float(self.lr.coef_[0, 0])

    def prob(self, energy_kj):
        return self.lr.predict_proba(self._x(energy_kj))[:, 1]

    def energy_at(self, p: float) -> float:
        """The energy (kJ) at which P(outcome) = p."""
        return float(10 ** ((np.log(p / (1 - p)) - self.a) / self.b))

    def odds_per_tenfold(self) -> float:
        """How many times the odds of damage grow when the energy is 10 times larger."""
        return float(np.exp(self.b))


def cv_auc(u: pd.DataFrame, X: np.ndarray, outcome: str = "damaged", folds: int = 5) -> float:
    """Cross-validated AUC: each strike is scored by a model that did not see it."""
    p = cross_val_predict(LogisticRegression(C=1e6, max_iter=1000), X, u[outcome].astype(int),
                          cv=folds, method="predict_proba")[:, 1]
    return float(roc_auc_score(u[outcome].astype(int), p))


def design_b(u: pd.DataFrame) -> pd.DataFrame:
    """Inputs for model B: log10(E), one 0/1 column per phase (Approach is the baseline), above 500 ft."""
    X = pd.DataFrame({"log10_E": np.log10(u.E_kJ.clip(lower=E_FLOOR_KJ))}, index=u.index)
    for ph in PHASES_B[1:]:
        X[f"phase_{ph}"] = (u.phase == ph).astype(int)
    X["above_500ft"] = (u.height_ft > 500).astype(int)
    return X


def fit_b(u: pd.DataFrame, outcome: str = "damaged"):
    """Model B on strikes in the four main phases with a known height. Returns (model, table of odds multipliers)."""
    v = u[u.phase.isin(PHASES_B) & u.height_ft.notna()]
    X = design_b(v)
    lr = LogisticRegression(C=1e6, max_iter=1000).fit(X, v[outcome].astype(int))
    table = pd.DataFrame({"input": X.columns, "coef": lr.coef_[0], "odds_multiplier": np.exp(lr.coef_[0])})
    return lr, table, v, X


def calibration(u: pd.DataFrame, curve: EnergyCurve, edges, labels) -> pd.DataFrame:
    """Predicted vs actual damage rate in each energy band. If the curve is right, the two columns agree."""
    d = pd.DataFrame({"band": pd.cut(u.E_kJ, edges, labels=labels, right=False),
                      "actual": u[curve.outcome], "predicted": curve.prob(u.E_kJ)})
    return (d.groupby("band", observed=True)
             .agg(strikes=("actual", "size"), predicted=("predicted", "mean"), actual=("actual", "mean"))
             .reset_index())
