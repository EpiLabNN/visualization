"""Headless figures for held-out estimates and training history."""

from pathlib import Path

import numpy as np


def save_figures(y_true, nn_predictions, baseline_predictions, history, output_dir) -> list[Path]:
    """Save parity, absolute-error, and learning-curve PNGs; close all figures."""
    truth = np.asarray(y_true, dtype=float)
    neural = np.asarray(nn_predictions, dtype=float)
    baseline = np.asarray(baseline_predictions, dtype=float)
    if truth.ndim != 1 or truth.size == 0 or neural.shape != truth.shape or baseline.shape != truth.shape:
        raise ValueError("Targets and both prediction arrays must be matching nonempty 1D arrays.")
    if not all(np.isfinite(values).all() for values in (truth, neural, baseline)):
        raise ValueError("Targets and predictions must be finite.")
    train_loss = np.asarray(history["train_mse"], dtype=float)
    validation_loss = np.asarray(history["validation_mse"], dtype=float)
    if train_loss.ndim != 1 or train_loss.size == 0 or validation_loss.shape != train_loss.shape:
        raise ValueError("Training and validation history must be matching nonempty 1D arrays.")
    if not all(np.isfinite(values).all() and np.all(values >= 0) for values in (train_loss, validation_loss)):
        raise ValueError("Loss history must be finite and nonnegative.")

    import matplotlib

    matplotlib.use("Agg", force=True)
    import matplotlib.pyplot as plt

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    paths = []

    fig, ax = plt.subplots(figsize=(6, 5), layout="constrained")
    try:
        ax.scatter(truth, baseline, label="SIR least squares", alpha=0.45, s=16)
        ax.scatter(truth, neural, label="Neural network", alpha=0.45, s=16)
        lower = float(min(truth.min(), neural.min(), baseline.min()))
        upper = float(max(truth.max(), neural.max(), baseline.max()))
        if lower == upper:
            lower, upper = lower - 0.01, upper + 0.01
        ax.plot([lower, upper], [lower, upper], "k--", linewidth=1, label="Perfect estimate")
        ax.set(xlabel="True beta (per day)", ylabel="Estimated beta (per day)", title="Held-out transmission estimates")
        ax.legend()
        paths.append(destination / "beta_estimates.png")
        fig.savefig(paths[-1], dpi=150)
    finally:
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4), layout="constrained")
    try:
        nn_errors = np.abs(truth - neural)
        baseline_errors = np.abs(truth - baseline)
        bins = np.linspace(0, max(float(nn_errors.max()), float(baseline_errors.max()), 1e-8), 31)
        ax.hist(baseline_errors, bins=bins, alpha=0.6, label="SIR least squares")
        ax.hist(nn_errors, bins=bins, alpha=0.6, label="Neural network")
        ax.set(xlabel="Absolute beta error (per day)", ylabel="Outbreaks", title="Held-out estimation errors")
        ax.legend()
        paths.append(destination / "absolute_error.png")
        fig.savefig(paths[-1], dpi=150)
    finally:
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4), layout="constrained")
    try:
        epochs = np.arange(1, len(train_loss) + 1)
        ax.plot(epochs, train_loss, label="Training")
        ax.plot(epochs, validation_loss, label="Validation")
        ax.set(xlabel="Epoch", ylabel="Beta MSE (per day squared)", title="Neural network learning curves")
        ax.legend()
        paths.append(destination / "training_loss.png")
        fig.savefig(paths[-1], dpi=150)
    finally:
        plt.close(fig)
    return paths
