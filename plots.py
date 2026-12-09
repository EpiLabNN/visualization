"""Headless figures for held-out estimates and training history."""

from pathlib import Path

import numpy as np


def _check_predictions(y_true, nn_predictions, baseline_predictions):
    truth = np.asarray(y_true, dtype=float)
    neural = np.asarray(nn_predictions, dtype=float)
    baseline = np.asarray(baseline_predictions, dtype=float)
    if truth.ndim != 1 or truth.size == 0 or neural.shape != truth.shape or baseline.shape != truth.shape:
        raise ValueError("Targets and both prediction arrays must be matching nonempty 1D arrays.")
    if not all(np.isfinite(values).all() for values in (truth, neural, baseline)):
        raise ValueError("Targets and predictions must be finite.")
    return truth, neural, baseline


def _check_history(history):
    train_loss = np.asarray(history["train_mse"], dtype=float)
    validation_loss = np.asarray(history["validation_mse"], dtype=float)
    if train_loss.ndim != 1 or train_loss.size == 0 or validation_loss.shape != train_loss.shape:
        raise ValueError("Training and validation history must be matching nonempty 1D arrays.")
    if not all(np.isfinite(values).all() and np.all(values >= 0) for values in (train_loss, validation_loss)):
        raise ValueError("Loss history must be finite and nonnegative.")
    return train_loss, validation_loss


def _pyplot():
    import matplotlib

    matplotlib.use("Agg", force=True)
    import matplotlib.pyplot as plt

    return plt


def _save_parity(plt, truth, neural, baseline, path):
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
        fig.savefig(path, dpi=150)
    finally:
        plt.close(fig)
    return path


def _save_error_histogram(plt, truth, neural, baseline, path):
    fig, ax = plt.subplots(figsize=(6, 4), layout="constrained")
    try:
        nn_errors = np.abs(truth - neural)
        baseline_errors = np.abs(truth - baseline)
        bins = np.linspace(0, max(float(nn_errors.max()), float(baseline_errors.max()), 1e-8), 31)
        ax.hist(baseline_errors, bins=bins, alpha=0.6, label="SIR least squares")
        ax.hist(nn_errors, bins=bins, alpha=0.6, label="Neural network")
        ax.set(xlabel="Absolute beta error (per day)", ylabel="Outbreaks", title="Held-out estimation errors")
        ax.legend()
        fig.savefig(path, dpi=150)
    finally:
        plt.close(fig)
    return path


def save_figures(y_true, nn_predictions, baseline_predictions, history, output_dir) -> list[Path]:
    """Save parity, absolute-error, and learning-curve PNGs; close all figures."""
    truth, neural, baseline = _check_predictions(y_true, nn_predictions, baseline_predictions)
    train_loss, validation_loss = _check_history(history)
    plt = _pyplot()

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    paths = [
        _save_parity(plt, truth, neural, baseline, destination / "beta_estimates.png"),
        _save_error_histogram(plt, truth, neural, baseline, destination / "absolute_error.png"),
    ]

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


def save_average_figures(seed_results, output_dir) -> list[Path]:
    """Save the same plots combined over several seeds.

    ``seed_results`` maps each seed to a dict with ``y_true``, ``nn_predictions``,
    ``baseline_predictions`` and ``history``. Estimates from all seeds are drawn
    together; with the same number of test outbreaks per seed, the combined MAE
    equals the average of the seeds' MAEs. Training runs differ in length
    (early stopping), so the learning curves show each seed's run on one plot
    rather than one averaged line. Dots mark each run's lowest validation error.
    """
    if not seed_results:
        raise ValueError("At least one seed is required.")
    checked = {seed: _check_predictions(r["y_true"], r["nn_predictions"], r["baseline_predictions"])
               for seed, r in seed_results.items()}
    truth, neural, baseline = (np.concatenate([c[i] for c in checked.values()]) for i in range(3))
    plt = _pyplot()

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    paths = [
        _save_parity(plt, truth, neural, baseline, destination / "beta_estimates.png"),
        _save_error_histogram(plt, truth, neural, baseline, destination / "absolute_error.png"),
    ]

    line_styles = ["-", "--", ":", "-."]
    fig, ax = plt.subplots(figsize=(6, 4), layout="constrained")
    try:
        for i, (seed, r) in enumerate(seed_results.items()):
            train_loss, validation_loss = _check_history(r["history"])
            epochs = np.arange(1, len(train_loss) + 1)
            style = line_styles[i % len(line_styles)]
            ax.plot(epochs, train_loss, color="C0", ls=style, lw=1.2, label=f"Training, seed {seed}")
            ax.plot(epochs, validation_loss, color="C1", ls=style, lw=1.2, label=f"Validation, seed {seed}")
            best = int(np.argmin(validation_loss))
            ax.plot(epochs[best], validation_loss[best], "o", color="C1", ms=6, mec="black")
        ax.set(xlabel="Epoch", ylabel="Beta MSE (per day squared)",
               title=f"Neural network learning curves, {len(seed_results)} seeds")
        ax.legend(fontsize=7, ncol=2)
        paths.append(destination / "training_loss.png")
        fig.savefig(paths[-1], dpi=150)
    finally:
        plt.close(fig)
    return paths
