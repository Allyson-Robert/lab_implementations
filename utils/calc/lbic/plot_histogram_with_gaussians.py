import matplotlib.pyplot as plt
import numpy as np

def plot_histogram_with_gaussians(
    hist,
    bin_centers,
    gaussians,
    ax=None,
    show_residual=True,
):
    """
    Plot histogram, total Gaussian fit, and individual Gaussian components.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 5))

    # Histogram
    ax.step(
        bin_centers,
        hist,
        where="mid",
        label="Histogram",
        color="black",
        linewidth=1.5,
    )

    # Individual Gaussians
    total = np.zeros_like(bin_centers, dtype=float)
    for i, g in enumerate(gaussians):
        y = (
            g["amplitude"]
            * np.exp(-(bin_centers - g["mean"]) ** 2 / (2 * g["sigma"] ** 2))
        )
        total += y
        ax.plot(
            bin_centers,
            y,
            linestyle="--",
            linewidth=1.2,
            label=f"G{i}: μ={g['mean']:.2f}",
        )

    # Total model
    ax.plot(
        bin_centers,
        total,
        color="red",
        linewidth=2.0,
        label="Total fit",
    )

    ax.set_xlabel("Bin center")
    ax.set_ylabel("Counts")
    ax.legend()
    ax.grid(alpha=0.3)

    if show_residual:
        ax2 = ax.twinx()
        ax2.plot(
            bin_centers,
            hist - total,
            color="gray",
            alpha=0.4,
            label="Residual",
        )
        ax2.set_ylabel("Residual")

    fig.savefig("histogram_with_gaussians.png", dpi=300)
