"""Statements the API and report share. Do not strengthen these claims."""

SIMULATED_FEDERATION = (
    "This is a simulated federated environment running on one computer. "
    "It demonstrates federated training logic. It does not mean each survey "
    "was held by a separate institution, and it does not provide differential "
    "privacy or any guarantee that model updates cannot leak information."
)

ANOMALY_INTERPRETATION = (
    "Potentially unusual galaxy structure — expert verification required. "
    "The score ranks how far an embedding sits from the known morphology "
    "distributions. It is not a probability of scientific novelty and it does "
    "not confirm a merger, a gravitational lens, or a newly discovered galaxy."
)

LOW_QUALITY_NOTE = (
    "A low-quality image is not labelled as an astronomical anomaly. "
    "Quality warnings mean the anomaly score may be misleading."
)

LICENCE_NOTE = (
    "Galaxy Zoo campaign datasets used here are published under CC BY-NC-SA 4.0 "
    "where the dataset card says so. That licence requires derivative trained "
    "models to be released as source code by publication, and it does not allow "
    "commercial use. Confirm each card again before publishing."
)
