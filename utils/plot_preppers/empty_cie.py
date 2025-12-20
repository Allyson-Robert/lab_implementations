import matplotlib
matplotlib.use("Agg")
import colour.plotting as cp

def get_empty_cie_diagram():
    fig, ax = cp.diagrams.plot_chromaticity_diagram_colours(
        diagram_colours="RGB",
        method='CIE 1931',
        standalone=False
    )
    return fig, ax