def get_band_colour_from_trace_colour(trace_colour: str, opacity: float = 0.2) -> str:
    """
    Convert a trace colour to a band colour by adding an alpha channel with the specified opacity.
    Assumes trace_colour is in hex format without alpha channel and returbs rgba(R, G, B, A) format.

    Args:
        trace_colour (str): The colour of the trace in hex format
        opacity (float): The desired opacity for the band colour (between 0 and 1).

    Returns:
        str: The band colour in rgba(R, G, B, A) format with the specified opacity.
    """
    # Remove the '#' from the hex colour if present
    trace_colour = trace_colour.lstrip('#')

    # Convert the hex colour to RGB values
    r = int(trace_colour[0:2], 16)
    g = int(trace_colour[2:4], 16)
    b = int(trace_colour[4:6], 16)

    # Return the band colour in rgba format with the specified opacity
    return f'rgba({r}, {g}, {b}, {opacity})'