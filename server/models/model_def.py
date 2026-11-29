"""
Shared MLOps Model Architecture Definitions
Allows robust, environment-independent model pickling and deserialization.
"""

import numpy as np

class RidgeRegressor:
    """Analytical L2-regularized linear model: w = (X^T X + alpha * I)^(-1) X^T y"""
    def __init__(self, alpha=1.0):
        self.alpha = alpha
        self.weights = None
        self.intercept = None

    def fit(self, X, y):
        n_samples, n_features = X.shape
        X_b = np.c_[np.ones((n_samples, 1)), X]
        I = np.eye(n_features + 1)
        I[0, 0] = 0.0 # Don't regularize intercept
        self.weights = np.linalg.solve(X_b.T @ X_b + self.alpha * I, X_b.T @ y)
        self.intercept = float(self.weights[0])
        self.coef_ = self.weights[1:]
        return self

    def predict(self, X):
        X = np.array(X)
        return X @ self.coef_ + self.intercept

class DecisionTreeNode:
    def __init__(self, feature=None, threshold=None, left=None, right=None, value=None):
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
        self.value = value

    @property
    def is_leaf(self):
        return self.value is not None

class DecisionTreeRegressor:
    def __init__(self, max_depth=6, min_samples_split=4):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.root = None

    def fit(self, X, y):
        self.root = self._build_tree(np.array(X), np.array(y), depth=0)
        return self

    def _build_tree(self, X, y, depth):
        n_samples, n_features = X.shape
        if depth >= self.max_depth or n_samples < self.min_samples_split or np.var(y) < 1e-6:
            return DecisionTreeNode(value=float(np.mean(y)))

        best_feat, best_thresh = None, None
        best_var_reduction = -float('inf')
        current_var = np.var(y) * n_samples

        for f in range(n_features):
            thresholds = np.percentile(X[:, f], [20, 40, 60, 80])
            for thresh in thresholds:
                left_mask = X[:, f] <= thresh
                right_mask = ~left_mask
                if np.sum(left_mask) < 2 or np.sum(right_mask) < 2:
                    continue

                left_var = np.var(y[left_mask]) * np.sum(left_mask)
                right_var = np.var(y[right_mask]) * np.sum(right_mask)
                reduction = current_var - (left_var + right_var)

                if reduction > best_var_reduction:
                    best_var_reduction = reduction
                    best_feat = f
                    best_thresh = thresh

        if best_feat is None:
            return DecisionTreeNode(value=float(np.mean(y)))

        left_mask = X[:, best_feat] <= best_thresh
        left_child = self._build_tree(X[left_mask], y[left_mask], depth + 1)
        right_child = self._build_tree(X[~left_mask], y[~left_mask], depth + 1)
        return DecisionTreeNode(best_feat, best_thresh, left_child, right_child)

    def predict(self, X):
        X = np.array(X)
        return np.array([self._predict_one(x, self.root) for x in X])

    def _predict_one(self, x, node):
        if node.is_leaf:
            return node.value
        if x[node.feature] <= node.threshold:
            return self._predict_one(x, node.left)
        return self._predict_one(x, node.right)

class RandomForestRegressor:
    def __init__(self, n_estimators=30, max_depth=7, min_samples_split=4, random_state=42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.trees = []

    def fit(self, X, y):
        X, y = np.array(X), np.array(y)
        np.random.seed(self.random_state)
        n_samples = len(X)
        self.trees = []

        for _ in range(self.n_estimators):
            sample_indices = np.random.choice(n_samples, size=n_samples, replace=True)
            tree = DecisionTreeRegressor(max_depth=self.max_depth, min_samples_split=self.min_samples_split)
            tree.fit(X[sample_indices], y[sample_indices])
            self.trees.append(tree)
        return self

    def predict(self, X):
        tree_preds = np.array([tree.predict(X) for tree in self.trees])
        return np.mean(tree_preds, axis=0)

class StandardScaler:
    def fit(self, X):
        self.mean_ = np.mean(X, axis=0)
        self.scale_ = np.std(X, axis=0)
        self.scale_[self.scale_ == 0] = 1.0
        return self

    def transform(self, X):
        return (np.array(X) - self.mean_) / self.scale_

    def fit_transform(self, X):
        return self.fit(X).transform(X)
