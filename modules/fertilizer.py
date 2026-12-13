"""Transparent nutrient screening rules; not a fertilizer-dose prescription."""

REFERENCE_NPK = {
    "rice": (80, 40, 40), "maize": (100, 50, 50), "wheat": (90, 45, 40),
    "cotton": (80, 40, 40), "sugarcane": (120, 60, 60), "potato": (100, 60, 100),
    "tomato": (100, 50, 80), "chickpea": (20, 40, 20), "banana": (100, 50, 100),
    "mungbean": (20, 40, 20), "groundnut": (20, 40, 40), "mustard": (60, 40, 20),
}


def fertilizer_guidance(crop: str, n: float, p: float, k: float):
    crop_key = crop.strip().lower()
    if crop_key not in REFERENCE_NPK:
        raise ValueError("Please select a supported crop.")
    reference = REFERENCE_NPK[crop_key]
    entered = (float(n), float(p), float(k))
    names = ("Nitrogen (N)", "Phosphorus (P)", "Potassium (K)")
    gaps = [max(0.0, target - current) for target, current in zip(reference, entered)]
    potential_gaps = [names[i] for i, gap in enumerate(gaps) if gap > 0]
    if potential_gaps:
        message = "Potential nutrient gaps: " + ", ".join(potential_gaps)
    else:
        message = "Entered values meet or exceed this illustrative reference profile. Do not add fertilizer solely from this screen."
    return {
        "message": message,
        "reference": dict(zip(names, reference)),
        "entered": dict(zip(names, entered)),
        "potential_gaps": potential_gaps,
        "caution": "Educational screening only. These are not fertilizer application rates. Confirm with a soil test and local agricultural recommendations before applying fertilizer.",
    }
