# Quantum Forge research edition

## Find a lab

Start on Overview. All original lab pages remain in the sidebar. **Research Center** collects repeatable experiments and the evidence assistant. **Advanced Labs** has a laboratory selector and eleven model pages, plus optional Amazon Braket access. Use the native selector with the keyboard or choose a named tab. Each experiment runs locally unless you explicitly configure and use a provider.

Select a preset, adjust its parameters and choose **Run model**. Open **History** to load a record. A saved result always belongs to its executed configuration. Edited settings can differ. Each completed workbench run has a JSON record with inputs and computed evidence, and a CSV table export. Lab CSV stores each table row as JSON in the values column. The input panel accepts exported lab JSON in its matching lab. The project is single-user. Keep sensitive data out of all imported files and free text.

## Design a reproducible study

1. In **Research Center** name the project, study and method. A project groups records by exact project name. Clear that field to browse recent records from all projects. A name alone does not create an empty project.
2. Select one of eight engines. The preset supplies a valid base configuration and numeric axes. For an HOM scan use photons with `{"experiment":"hom","shots":512}` and `{"transmission":[0.25,0.5,0.75],"contrast":[1,0.5]}`. Seeds 42, 100, 200 and one repeat give 18 trials. The ideal central coincidence probability is zero for balanced splitters and unit overlap. The mean of sampled outcomes can differ at other settings.
3. Each additional repeat increases the starting seed by one. Seed ranges must be disjoint and below 2³¹. The same seeds are paired across settings. You can use up to four numeric top-level axes and 96 trials. Leave axes as `{}` to replicate a fixed configuration. The worker time limit applies to the whole batch. If benchmarking QAOA, begin with two seeds and a small iteration budget.
4. Choose **Run study**. You can navigate away. Completed rows are checkpointed by the parent process. After cancellation, timeout or restart, open the record from History and choose **Resume saved trials**. This creates a new record that points to the original and checks the configuration digest of completed trials. A trial in progress may need to run again. Use a fresh study after changing methods or package versions.
5. Select a measure. The table shows the sample count, mean, sample SD and SEM. SD and SEM are undefined for one observation. Missing solver objectives are excluded. Differences are current minus reference on matching grid settings. Check both designs before comparing. A statistical difference alone does not establish a hardware advantage.
6. Use JSON for replay, CSV for analysis and MD or HTML to read a report. Under **Import a study or design** choose a study JSON file. Import validates the design and leaves execution to you. An imported report does not overwrite stored results.

## Advanced Labs

| Lab | First experiment | How to interpret it |
| --- | --- | --- |
| Constrained optimization | Run Assignment, then change a cost in the objective | Minimize a named integer polynomial. Products use `a*b`. Each equality or inequality has integer `terms`, `relation` and `rhs`. Look for cost 3 on the example. Check original feasibility and absolute gap. |
| Quantum machine learning | Run XOR, then change qubits and inference noise | Compare logistic regression, fidelity kernel, variational parity and hybrid sigmoid models. Follow training and validation loss. Test metrics use the separate held-out set. Numeric CSV has no header, one sample per row and the final 0/1 label. Use 1–12 features, at least 6 examples per class and at most 240 samples. |
| Error correction | Compare X, Z and XYZ failure rates at low noise | Rates are exact Pauli-channel probabilities. Syndrome tables show the four most probable patterns per case. Observed values include sampling and readout noise. Inversion and extrapolation may leave the physical interval. |
| Dynamic circuits | Compare Bell density with Feed-forward | READ stores one classical bit. IF1 applies the next gate conditionally. RESET discards and reinitializes its wire. Magnitudes use color. The table and JSON preserve phase information. Compare depth, operation counts and output density before and after compilation. |
| Programmable photonics | Use the component editor or edit BS and P instructions | Input array length sets 2–6 modes. At most four photons. Splitter T is power transmission, phase is in radians. Compare ideal occupations and detector events. Dual rail X exchanges rails up to a global phase. |
| Hardware engineering | Try Ramsey, echo, T1, dephasing, amplitude and readout calibration | Edit apparatus JSON or the qutrit pulse rows. Durations are µs and frequencies are MHz unless marked GHz. The GHZ comparison uses independent line and all-pairs profiles. Every calibration is simulated. |
| Supply chain | Import a cost matrix and set capacities | See [planning data](operations.md). Use numeric headerless CSV for costs or JSON for full inputs. |
| Quantum networks | Edit links and the path. Change swap success to zero | The chosen path must use distinct connected nodes. Compare pair distribution, teleportation fidelity, decoding and BB84/E91 sifting. No keys are supplied for real use. |
| Molecular chemistry | Scan H₂ from 0.4 to 2 Å | Compare VQE and diagonalization in the same basis. JSON stores Hamiltonians and optimized angles. A small variational error does not estimate basis error. |
| Quantum Academy | Predict the first Born probability, then write assembly for Bell preparation | Correct progress survives reload in the same SQLite store. The coding exercises use two wires. Use H q0 and CX q0,q1 on separate lines for the positive Bell state. |
| Space mission planning | Inspect supplied contacts and edit time, station, satellite, units and values | Times are half-open minute intervals. A satellite or station cannot be double-booked. Costs minimize negative mission value. Cargo and resources use only the shared budget. Relay costs use one unit of directed flow. No orbit or flight model is invoked. |

## Optional assistance and providers

**Research Center → Research assistant** retrieves local reference material and inspects a selected record. Ask about a topic such as Bell pairs, interference, QAOA or calibration. The default path uses text retrieval and deterministic record analysis. Choose **Load into designer** to review settings, or save the proposed JSON. The eight study engines support direct replication. For other record types it offers an independent starter experiment. There is no automatic execution.

For optional free-form explanations, run an offline Ollama installation on loopback port 11434 with a locally installed model and cloud features disabled. Set `QF_LOCAL_MODEL` to its local name before launching Quantum Forge. Check the offline explanation box for each request where appropriate. This sends your question and selected evidence to that local process only. Verify any generated explanation against the displayed record. Model output never initiates actions. No language model is bundled.

**Advanced Labs → External hardware** uses the [Braket adapter](provider.md). Discovery and paid submissions are off by default. Keep credentials in the external AWS credential chain. Never paste secrets into any study or lab field.

## Resource limits and troubleshooting

A single local worker executes one job at a time. Default budgets are 45 seconds and 1,024 MiB RSS. Shorten the grid or reduce epochs, shots, matrix size or optimizer iterations after a timeout. Check the saved failure message and retry with the preset. Use **Cancel run** to stop a local compute job. Closing the page alone does not stop it. The main History view shows 200 recent records. Academy progress is queried independently from all completed assessments. No automatic cross-device sync of personal records is performed.
