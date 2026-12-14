"""Lossless two-mode photon counting with ideal number-resolving detectors."""
import math
from time import perf_counter
from typing import Literal

import numpy as np
from pydantic import Field

from .models import StrictModel, MAX_SHOTS


class PhotonRequest(StrictModel):
    experiment: Literal['single', 'hom']
    transmission: float = Field(default=0.5, ge=0, le=1, strict=True)
    contrast: float = Field(default=1, ge=0, le=1, strict=True)
    shots: int = Field(default=min(1024, MAX_SHOTS), ge=1, le=MAX_SHOTS, strict=True)
    seed: int = Field(default=42, ge=0, lt=2**31, strict=True)


def run_photons(config: PhotonRequest):
    start = perf_counter()
    rng = np.random.default_rng(config.seed)
    t = config.transmission
    r = 1 - t
    baseline = t*t + r*r
    depth = 2*t*r*config.contrast
    single = config.experiment == 'single'
    if single:
        # Identical couplers with imaginary reflection amplitudes. D0 is dark
        # for equal paths and balanced couplers, as in the classical MZI.
        axis = 'phase_rad'
        grid = np.linspace(0, 2 * math.pi, 81)
        target = '10'
        model = 'Single photon |1,0⟩ through two identical couplers'
    else:
        # Delay is in units of the RMS width of the Gaussian overlap dip.
        axis = 'delay_sigma'
        grid = np.linspace(-5, 5, 81)
        target = '11'
        model = 'One photon per input |1,1⟩ through one coupler'

    series = []
    for x in grid:
        interference = math.cos(x) if single else math.exp(-x*x/2)
        probability = min(1., max(0., baseline - depth * interference))
        if single:
            outcomes = {'10': probability, '01': 1 - probability}
        else:
            bunch = (1 - probability) / 2
            outcomes = {'11': probability, '20': bunch, '02': bunch}
        counts = rng.multinomial(config.shots, list(outcomes.values()))
        row = {axis: float(x), 'frequency': int(counts[0]) / config.shots,
               'stderr': math.sqrt(probability * (1 - probability) / config.shots)}
        for name, count in zip(outcomes, counts):
            row['p_' + name] = outcomes[name]
            row['count_' + name] = int(count)
        series.append(row)

    return {
        'kind': 'photons', 'backend': 'Two-mode photon counting', 'model': model,
        'versions': {'numpy': np.__version__, 'model': '1'},
        'seed': config.seed, 'shots': config.shots, 'runtime_s': perf_counter() - start,
        'series': series,
        'metrics': {'visibility': depth / baseline, 'baseline': baseline,
                    'minimum': baseline - depth, 'target': target},
        'limitations': [
            'Ideal number-resolving detectors, fixed photon input and lossless optics.',
            'Independent trials at each setting. No dark counts or multipair emission.',
            'Contrast scales path coherence.' if single else
            'Squared wavepacket overlap follows a Gaussian in normalized delay.',
        ],
    }
