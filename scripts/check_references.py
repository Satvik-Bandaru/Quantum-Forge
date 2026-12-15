"""Reproduce the optical and molecular audit grids without a server or database."""
import json
from importlib.metadata import version
from platform import python_version

import numpy as np

from backend import fock, molecules, photons


def optical_grid():
    errors = []
    for transmission in np.linspace(0, 1, 21):
        for overlap in np.linspace(0, 1, 11):
            # Sum the transmitted and reflected coincidence paths. The two
            # reflection phases give a minus sign in the interference term.
            expected = 1 - 2 * transmission * (1 - transmission) * (1 + overlap)
            network = fock.run(fock.Inputs(program=f"BS 0 1 {transmission}", overlap=overlap))
            pair = next(row for row in network["tables"]["Before loss"] if row["state"] == (1, 1))
            scan = photons.run_photons(photons.PhotonRequest(
                experiment="hom", transmission=transmission, contrast=overlap
            ))
            errors.append([abs(pair["mixture"] - expected), abs(scan["series"][40]["p_11"] - expected)])
    peak = np.max(errors, axis=0)
    if not np.all(peak < 1e-14):
        raise ArithmeticError("HOM probabilities differ from the two-path reference")
    return {"settings": len(errors), "fock_max_abs_error": peak[0], "scan_max_abs_error": peak[1]}


def molecular_grid():
    rows = []
    for species in ("H2", "H2+", "HeH+"):
        for distance in (0.35, 0.74, 2.4):
            h = molecules.hamiltonian(species, distance)
            reference = np.linalg.eigvalsh(h)[0]
            energy, _, _ = molecules.vqe(h)
            rows.append({"molecule": species, "distance_A": distance, "reference_Ha": reference,
                         "vqe_Ha": energy, "abs_error_Ha": abs(energy - reference)})
    if any(not row["abs_error_Ha"] < 1e-7 for row in rows):
        raise ArithmeticError("VQE disagrees with the same-basis ground state")
    return {"basis": "STO-3G 1s", "rows": rows, "max_abs_error_Ha": max(r["abs_error_Ha"] for r in rows)}


if __name__ == "__main__":
    report = {
        "python": python_version(),
        "packages": {name: version(name) for name in ("numpy", "scipy", "qiskit")},
        "ideal_HOM": optical_grid(),
        "within_basis_VQE": molecular_grid(),
    }
    print(json.dumps(report, indent=2, allow_nan=False))
