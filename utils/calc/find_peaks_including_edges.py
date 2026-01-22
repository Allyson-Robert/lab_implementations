import numpy as np
from scipy.signal import find_peaks

def find_peaks_including_edges(y, **kwargs):
    y = np.asarray(y)

    # Let scipy find the internal peaks
    peaks, props = find_peaks(y, **kwargs)

    # Manually determine if edges are local maxima exceeding the prominence
    edge_peaks = []
    low_prominence = kwargs["prominence"] if "prominence" in kwargs else 0

    if len(y) >= 2:
        if y[0] > y[1] and y[0] > low_prominence:
            edge_peaks.append(0)
        if y[-1] > y[-2] and y[-1] > low_prominence:
            edge_peaks.append(len(y) - 1)

    if not edge_peaks:
        return peaks, props

    # Append edge peaks
    all_peaks = np.concatenate([peaks, edge_peaks])

    # Extend props with NaNs for edge peaks
    n_edge = len(edge_peaks)
    for key, val in props.items():
        props[key] = np.concatenate([val, np.full(n_edge, np.nan)])

    # Keep ordering consistent (important!)
    order = np.argsort(all_peaks)
    all_peaks = all_peaks[order]

    for key in props:
        props[key] = props[key][order]

    return all_peaks, props
