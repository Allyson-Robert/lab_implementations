import numpy as np

def build_lbic_notch_mask(
    kx,
    ky,
    base_k=5.0,
    n_harm=3,
    sigma_px=2.0,
):
    """
    Construct a 2D frequency-domain notch mask for removing scan-induced
    periodic artefacts in LBIC data.

    The mask is constructed as a discrete harmonic comb at the expected
    frequency locations and convolved with an isotropic Gaussian in k-space.
    The Gaussian width is defined in FFT pixel units (sigma_px), ensuring that
    the notch width matches the observed sharpness of the peaks and remains
    invariant with respect to image size.

    Context
    ----------
    The dominant artefacts originate from the mechanical stepping periodicity
    of the scan stage. In this system, the fundamental spatial period is
    approximately 200 µm, corresponding to a base spatial frequency of
    ~5 mm^-1.

    In coupled kinematic systems (e.g. CoreXY-like geometries), diagonal motion
    combines contributions from multiple actuators. Note that the belt travel
    differs from the Euclidean displacement in the sample plane.

    For identically configured scan axes, motion along the laboratory x and y
    directions is driven by actuators with the same mechanical periodicity. As
    a result, the same fundamental spatial frequency appears independently in
    both kx and ky, leading to diagonally aligned Fourier peaks at:
        (±base_k, ±base_k) mm^-1.

    These diagonal components do not represent physical spatial periods. They
    arise from actuator periodicity and coupling elements such as pulleys and
    belts.

    The default number of harmonics (n_harm = 3) reflects the assumed stepping
    resolution of the scan system as the highest possible frequency is related
    to this resolution. For 25um steps the fourth harmonic would fall just
    outside the frequency range.

    Parameters
    ----------
    kx, ky : 1D ndarray
        FFT frequency axes in mm^-1 (fftshifted).
    base_k : float
        Fundamental spatial frequency in mm^-1 (default: 5.0).
    n_harm : int
        Number of harmonics to suppress (default captures all harmonics
        expected for a 25 µm stepping resolution).
    sigma_px : float
        Gaussian standard deviation in FFT pixels.

    Returns
    -------
    mask : 2D ndarray
        Multiplicative frequency-domain notch mask.
    """

    nx = kx.size
    ny = ky.size

    KX, KY = np.meshgrid(kx, ky)

    # Frequency pixel size (mm^-1 per pixel)
    dkx = abs(kx[1] - kx[0])
    dky = abs(ky[1] - ky[0])

    # Isotropic Gaussian width in physical units
    dk = min(dkx, dky)
    sigma_k = sigma_px * dk

    # Start with all-pass
    mask = np.ones((ny, nx), dtype=np.float64)

    # Discrete harmonic comb (diagonal peaks)
    centers = []
    for n in range(1, n_harm + 1):
        a = n * base_k
        centers.extend([
            (+a, +a), (+a, -a),
            (-a, +a), (-a, -a),
        ])

    # Convolution: multiplicative Gaussian notches
    for cx, cy in centers:
        d2 = (KX - cx) ** 2 + (KY - cy) ** 2
        mask *= (np.exp(-d2 / (2.0 * sigma_k ** 2)))

    return mask