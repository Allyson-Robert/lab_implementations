"""
LBIC Region Clustering Library
==============================

Purpose
-------
Segment LBIC images into spatially contiguous regions using
spatially-aware clustering, then compute per-region current
statistics and histograms.

Key Principles
--------------
- Region-first, histogram-second
- Spatial locality is enforced explicitly
- No assumption of global intensity separability
- Deterministic and debuggable

Dependencies
------------
- numpy
- scikit-learn

Author
------
Designed for LBIC spatial current maps
"""

from dataclasses import dataclass
import numpy as np


# -----------------------------------------------------------------------------
# Data container
# -----------------------------------------------------------------------------

@dataclass
class RegionStats:
    label: int
    n_pixels: int
    mean_current: float
    median_current: float
    std_current: float
    histogram: tuple  # (counts, bin_edges)


# -----------------------------------------------------------------------------
# Feature construction
# -----------------------------------------------------------------------------

def build_feature_matrix(
    image,
    x_coords,
    y_coords,
    mask=None,
    w_xy=1.0,
    w_i=0.3,
):
    """
    Construct feature vectors (x, y, I) with anisotropic weighting.

    Parameters
    ----------
    image : 2D ndarray
        LBIC current image
    x_coords, y_coords : 1D or 2D ndarray
        Spatial coordinates (mm or px)
    mask : 2D bool ndarray, optional
        Valid-pixel mask
    w_xy : float
        Spatial weight
    w_i : float
        Current weight

    Returns
    -------
    features : ndarray, shape (N, 3)
    valid_mask : 2D bool ndarray
    """

    if image.shape != x_coords.shape:
        X, Y = np.meshgrid(x_coords, y_coords)
    else:
        X, Y = x_coords, y_coords

    if mask is None:
        mask = np.isfinite(image)

    # Normalize spatial coordinates
    Xn = (X - X.mean()) / X.std()
    Yn = (Y - Y.mean()) / Y.std()

    # Normalize current
    In = (image - np.mean(image[mask])) / np.std(image[mask])

    features = np.column_stack([
        w_xy * Xn[mask].ravel(),
        w_xy * Yn[mask].ravel(),
        w_i  * In[mask].ravel(),
    ])

    return features, mask


# -----------------------------------------------------------------------------
# Clustering backends
# -----------------------------------------------------------------------------

def gmm_cluster(features, n_regions, random_state=0):
    """
    Gaussian Mixture Model clustering.

    Fixed number of regions, smooth boundaries.
    """
    from sklearn.mixture import GaussianMixture

    gmm = GaussianMixture(
        n_components=n_regions,
        covariance_type="full",
        random_state=random_state
    )
    return gmm.fit_predict(features)


def dbscan_cluster(features, eps=0.2, min_samples=50):
    """
    Density-based spatial clustering.

    Automatically determines region count and isolates noise.
    """
    from sklearn.cluster import DBSCAN

    db = DBSCAN(eps=eps, min_samples=min_samples)
    return db.fit_predict(features)


# -----------------------------------------------------------------------------
# Label reconstruction
# -----------------------------------------------------------------------------

def labels_to_image(flat_labels, mask, shape):
    """
    Reconstruct label image from flattened clustering output.
    """
    label_img = np.full(shape, -1, dtype=np.int32)
    label_img[mask] = flat_labels
    return label_img


# -----------------------------------------------------------------------------
# Region statistics
# -----------------------------------------------------------------------------

def compute_region_stats(image, label_img, bins=100):
    """
    Compute per-region statistics and current histograms.
    """
    regions = {}

    for lbl in np.unique(label_img):
        if lbl < 0:
            continue

        values = image[label_img == lbl]

        hist = np.histogram(values, bins=bins)

        regions[lbl] = RegionStats(
            label=lbl,
            n_pixels=values.size,
            mean_current=float(values.mean()),
            median_current=float(np.median(values)),
            std_current=float(values.std()),
            histogram=hist,
        )

    return regions


# -----------------------------------------------------------------------------
# High-level API
# -----------------------------------------------------------------------------

def cluster_lbic_regions(
    image,
    x_coords,
    y_coords,
    mask=None,
    method="dbscan",
    n_regions=5,
    bins=100,
    w_xy=1.0,
    w_i=0.3,
    **kwargs,
):
    """
    Cluster LBIC image into spatial regions and compute statistics.

    Parameters
    ----------
    image : 2D ndarray
        LBIC current map
    x_coords, y_coords : 1D or 2D ndarray
        Spatial coordinates
    mask : 2D bool ndarray, optional
        Valid-pixel mask
    method : {"gmm", "dbscan"}
        Clustering backend
    n_regions : int
        Number of regions (GMM only)
    bins : int
        Histogram bins per region
    w_xy, w_i : float
        Spatial and current weighting
    kwargs : dict
        Passed to clustering backend

    Returns
    -------
    label_image : 2D ndarray
        Integer region labels
    regions : dict
        {label: RegionStats}
    """

    features, valid_mask = build_feature_matrix(
        image,
        x_coords,
        y_coords,
        mask=mask,
        w_xy=w_xy,
        w_i=w_i,
    )

    if method == "gmm":
        flat_labels = gmm_cluster(features, n_regions)
    elif method == "dbscan":
        flat_labels = dbscan_cluster(features, **kwargs)
    else:
        raise ValueError(f"Unknown clustering method: {method}")

    label_img = labels_to_image(
        flat_labels,
        valid_mask,
        image.shape,
    )

    regions = compute_region_stats(
        image,
        label_img,
        bins=bins,
    )

    return label_img, regions
