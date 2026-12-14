# Photon counting

Open **Quantum Optics**. Each scan uses 81 settings, with independent trials at each setting. The two digits in an outcome are photon numbers at D0 and D1 in that order. Detectors resolve photon number perfectly. There is no loss, detector noise or multipair emission. The classical Photonics Lab models continuous power separately.

## Single-photon Mach–Zehnder

Input |1,0⟩ passes through two identical lossless splitters with transmission T, reflection R = 1 − T and reflection amplitude i√R. A relative phase φ is applied between them. For a coherent input the two D0 path amplitudes sum to T exp(iφ) − R. A real coherence factor C in [0,1] scales the cross term.

- P(10) = T² + R² − 2TR C cos φ
- P(01) = 1 − P(10)

The phase runs from 0 to 2π radians. At T = 0.5 and C = 1 the D0 probability is zero at phase 0 and one at π. Each trial produces exactly one click. The fringe alone also has a classical wave explanation.

## Hong–Ou–Mandel

One photon enters each port of a single lossless splitter. The coincidence amplitudes at perfect overlap are T and −R. For distinguishable photons, independent alternatives give T² + R². Use squared mode overlap M = C exp(−x²/2), where C is peak squared overlap and x is relative delay divided by the RMS width of the overlap curve. The scan covers −5 to +5 in these units.

- P(11) = T² + R² − 2TR M
- P(20) = P(02) = TR(1 + M)

At zero delay, full overlap and T = 0.5, the two photons always exit together with equal probabilities for either port. Set C to zero to get a flat 50% coincidence probability. An unbalanced splitter leaves a residual (T − R)² at perfect overlap.

## Reading the results

Both scans use baseline B = T² + R² and visibility 2TR C / B. For the fringe this is (max − min)/(max + min). For the dip it is (B − min)/B using the asymptotic distinguishable baseline. The displayed standard error is √(p(1 − p)/N) for the target event at the selected point.

NumPy draws one multinomial sample of N trials per setting in ascending order from a seeded generator. JSON contains the configuration and model version. CSV gives the coordinate, exact probabilities, counts, observed target fraction, standard error and provenance. Use the same NumPy version when reproducing draws.
