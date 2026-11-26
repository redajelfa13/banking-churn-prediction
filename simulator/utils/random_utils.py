import random


def weighted_choice(options: dict):
    """
    Example:

    {
        "Male":0.55,
        "Female":0.45
    }
    """

    names = list(options.keys())
    weights = list(options.values())

    return random.choices(
        names,
        weights=weights,
        k=1
    )[0]