import numpy as np
from implementations.utils.calc.find_peaks_including_edges import find_peaks_including_edges
from scipy.optimize import curve_fit
from scipy.stats import norm


# ------------------------------------------------------------
# 1) Histogram
# ------------------------------------------------------------

def compute_histogram(currents, bins=512):
    """
    Compute raw-count histogram.

    Returns
    -------
    hist : ndarray
        Counts per bin
    bin_centers : ndarray
        Center value of each bin
    bin_edges : ndarray
    """
    hist, bin_edges = np.histogram(currents, bins=bins)
    bin_centers = 0.5 * (bin_edges[:-1] + bin_edges[1:])
    return hist, bin_centers, bin_edges


# ------------------------------------------------------------
# 2) Background + outlier filtering
# ------------------------------------------------------------

def filter_histogram_background(
    hist,
    bin_centers,
    low_peak_prominence=0.02
):
    """
    Remove low-current background peak and high-current outliers.

    Returns
    -------
    mask : ndarray[bool]
        Mask selecting bins to keep
    thresholds : dict
        {'low': value, 'high': value}
    """
    # Normalize for peak finding (sets highest peak to 1 and every other peak/value as a fraction of that)
    h_norm = hist / np.max(hist)

    # Find indices and properties of peaks higher than low_peak_prominence threshold
    peaks, props = find_peaks_including_edges(h_norm, prominence=low_peak_prominence)

    # Sort peak indexes by current (low to high current magnitude)
    peaks = peaks[np.argsort(np.abs(bin_centers[peaks]))]

    # Start with thresholds at first and last peak
    low_threshold, high_threshold = bin_centers[peaks[0]], bin_centers[peaks[-1]]

    # Searches for a valley between the first two peaks (lowest current peaks)
    if len(peaks) >= 2:
        # Assume lowest-current peak is background
        p0, p1 = np.sort(peaks[:2])

        # Detect valley between peaks by finding a minimum in histogram counts
        valley_idx = np.argmin(hist[p0:p1]) + p0
        low_threshold = bin_centers[valley_idx]

    # Find where the histogram drops below the low prominence threshold on the high-current side
    if bin_centers[peaks[-1]] < 0:
        search_range = range(peaks[-1], 0, -1) # Search backwards for negative currents
    else:
        search_range = range(peaks[-1], len(hist), 1) # Search forwards for positive currents

    # Detect when the histogram dips below the prominence threshold
    # Note: This detects the first instance and does not care if it goes back above later
    for idx in search_range:
        if h_norm[idx] < low_peak_prominence:
            high_threshold = bin_centers[idx]
            break

    if low_threshold == high_threshold:
        raise ValueError("Could not determine valid low and high thresholds from histogram peaks.")

    # Filter the histogram to only include bins within thresholds
    filtered_bins = []
    filtered_histogram = []
    for current, count in zip(bin_centers, hist):
        if abs(low_threshold) <= abs(current) <= abs(high_threshold):
            filtered_bins.append(current)
            filtered_histogram.append(count)

    return np.asarray(filtered_histogram), np.asarray(filtered_bins)


# ------------------------------------------------------------
# 3) Gaussian fitting
# ------------------------------------------------------------

# Gaussian sum model
def _gaussian_sum(x, *params):
    """
    params = [A1, mu1, sigma1, A2, mu2, sigma2, ...]
    """
    y = np.zeros_like(x)
    for i in range(0, len(params), 3):
        A, mu, sigma = params[i:i+3]
        y += A * np.exp(-(x - mu) ** 2 / (2 * sigma ** 2))
    return y

# Defines margins within which to search for each Gaussian parameter, currently within the bin width for means
def _build_bounds(peak_centers, bin_width, k, mean_tolerance=3):
    """
    Defines bounds for gaussian peak parameters [{'amplitude', 'mean', 'sigma'}]
    A tolerance for the mean can be specified in terms of bin widths, set to 3 by default.
    """
    lower = []
    upper = []
    for mu in peak_centers:
        lower.extend([0.0, mu - mean_tolerance * bin_width, bin_width / 10])
        upper.extend([np.inf, mu + mean_tolerance * bin_width, np.ptp(peak_centers)])
    return lower, upper

# Find residual peaks in histogram after subtracting model
def _find_residual_peaks(hist, model, bin_centers, prominence):
    residual = hist - model
    residual = np.clip(residual, 0, None)

    r_norm = residual / (np.max(residual) + 1e-12)
    idxs, _ = find_peaks_including_edges(r_norm, prominence=prominence)
    return idxs

# Main fitting function
def fit_gaussians_to_histogram(
    hist,
    bin_centers,
    max_components=6,
    low_peak_prominence=0.02
):
    """
    Fit multiple Gaussians using Poisson deviance + BIC with
    residual-structure stopping criteria.

    Returns
    -------
    gaussians : list of dict
        [{'amplitude', 'mean', 'sigma'}]
    """
    best_bic = np.inf
    best_params = None
    n = np.sum(hist)

    # --- initial peak detection ---
    h_norm = hist / np.max(hist)
    peak_idxs, _ = find_peaks_including_edges(
        h_norm, prominence=low_peak_prominence
    )
    peak_idxs = peak_idxs[np.argsort(bin_centers[peak_idxs])]
    current_peaks = list(peak_idxs)

    bin_width = np.diff(bin_centers).mean()
    eps = 1e-12

    for iteration in range(max_components - len(current_peaks) + 1):

        # --- initial guess ---
        p0 = []
        for idx in current_peaks:
            p0.extend([
                hist[idx],                         # amplitude (counts)
                bin_centers[idx],                  # mean
                np.std(bin_centers) / (2 * len(current_peaks))
            ])

        bounds = _build_bounds(
            [bin_centers[i] for i in current_peaks],
            bin_width=bin_width,
            k=len(current_peaks),
        )

        try:
            popt, _ = curve_fit(
                _gaussian_sum,
                bin_centers,
                hist,
                p0=p0,
                bounds=bounds,
                maxfev=20000,
            )
        except RuntimeError:
            break

        # --- model evaluation ---
        model = _gaussian_sum(bin_centers, *popt)
        model = np.clip(model, eps, None)

        # --- Poisson deviance (goodness of fit) ---
        y = hist
        lam = model

        deviance = 2.0 * np.sum(
            lam - y + y * np.log((y + eps) / lam)
        )

        # --- normalized (Pearson) residuals ---
        r = (y - lam) / np.sqrt(np.maximum(lam, 1.0))
        r_rms = np.sqrt(np.mean(r**2))
        r_max = np.max(np.abs(r))

        # --- BIC (still used, but not alone) ---
        k_params = 3 * len(current_peaks)
        bic = k_params * np.log(n) + deviance

        # --- accept model only if it is meaningfully better ---
        improves_bic = bic < best_bic - 10.0     # strong evidence only
        residuals_noise_like = r_rms < 1.1
        no_large_excursions = r_max < 3.5

        if improves_bic:
            best_bic = bic
            best_params = popt

        # --- stopping condition: residuals are just noise ---
        if residuals_noise_like and no_large_excursions:
            break

        # --- residual peak discovery ---
        new_idxs = _find_residual_peaks(
            hist, model, bin_centers, prominence=low_peak_prominence
        )
        new_idxs = [i for i in new_idxs if i not in current_peaks]

        if not new_idxs:
            break

        # Add the strongest residual peak only (greedy)
        strongest = max(new_idxs, key=lambda i: hist[i])
        current_peaks.append(strongest)

    # --- prepare output ---
    if best_params is None:
        return []

    gaussians = []
    for i in range(0, len(best_params), 3):
        gaussians.append({
            "amplitude": best_params[i],
            "mean": best_params[i + 1],
            "sigma": abs(best_params[i + 2]),
        })

    return gaussians

# ------------------------------------------------------------
# 4) Gaussian assignment
# ------------------------------------------------------------

def assign_currents_to_gaussians(currents, gaussians, sigma_cutoff=3.0):
    """
    Assign each current to the most likely Gaussian.

    Returns
    -------
    labels : ndarray[int]
        -1 means unassigned
    """
    currents = np.asarray(currents)
    labels = np.full(currents.shape, -1, dtype=int)

    if not gaussians:
        return labels

    # Prepare PDF evaluations
    pdfs = np.zeros((len(gaussians), len(currents)))

    for i, g in enumerate(gaussians):
        pdfs[i] = norm.pdf(currents, g["mean"], g["sigma"])

        # Enforce hard cutoff
        mask = np.abs(currents - g["mean"]) > sigma_cutoff * g["sigma"]
        pdfs[i][mask] = 0.0

    # Assign labels based on maximum PDF value
    best = np.argmax(pdfs, axis=0)
    maxvals = np.max(pdfs, axis=0)

    # Assign labels only where max PDF > 0
    labels[maxvals > 0] = best[maxvals > 0]

    return labels


# ------------------------------------------------------------
# 5) Image labeling
# ------------------------------------------------------------

def label_image_by_gaussians(image, gaussians, sigma_cutoff=3.0):
    """
    Label each pixel according to Gaussian membership.

    Returns
    -------
    label_image : ndarray[int]
        Same shape as image, -1 means unassigned
    """
    image=np.asarray(image)
    flat = image.ravel()
    labels = assign_currents_to_gaussians(flat, gaussians, sigma_cutoff)
    return labels.reshape(image.shape)
