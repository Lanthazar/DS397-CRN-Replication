# DS397 — Chemical Reaction Network Discovery

## Project Overview

This project replicates and extends selected experiments from:

Derivative-Free Domain-Informed Data-Driven Discovery of Sparse
Kinetic Models (2025).

Paper: https://doi.org/10.1021/acs.iecr.4c02981

Original repository:
https://github.com/siddharth-prabhu/ParameterEstimationConstraints

## 1. Project Objectives

Compare four methods for discovering chemical reaction networks
from synthetic concentration data:

- Conventional SINDy
- Unconstrained derivative-free SINDy
- Mass-constrained derivative-free SINDy
- Chemistry-constrained derivative-free SINDy

We investigate two reaction networks:

- Kosir: linear chemical reaction network
- Michaelis-Menten: nonlinear chemical reaction network

We examine the effects of:

- Measurement noise
- Sampling frequency
- Number of independent trajectories

## 2. Software Requirements

- Git
- Python 3.11
- Terminal or command-line interface

The replication environment was developed on macOS.

Conda is not required. We use Python's built-in virtual
environment functionality (venv).

## 3. Clone the Repository

Clone our DS397 fork and select the ds397-replication branch.

```bash
git clone -b ds397-replication https://github.com/Lanthazar/DS397-CRN-Replication.git
cd DS397-CRN-Replication
```

## 4. Install Python 3.11

On macOS, using Homebrew:

```bash
brew install python@3.11
```

Verify the Python version:

```bash
python3.11 --version
```

Python 3.11 can coexist with newer Python versions.

## 5. Create a Virtual Environment

From inside the repository:

```bash
python3.11 -m venv .venv311
source .venv311/bin/activate
```

Verify that the virtual environment is active:

```bash
python --version
```

The terminal prompt should display (.venv311).

## 6. Install Dependencies

Install the package versions recorded in our replication
environment:

```bash
python -m pip install -r requirements_ds397.txt
```

Verify the installation:

```bash
python main.py --help
```

If the command-line help appears, the program has successfully
loaded its primary dependencies.

## 7. Reproduce the Kosir Baseline

Run the following command:

```bash
python main.py --system kosir --problem LS --noise_study 0 --degree 1 --nexpt 6 --dt 0.01 --stlsq_threshold 0.01 --stlsq_alpha 0 --seed 20 --max_workers 1 --dir kosir_clean
```

This experiment uses:

- Zero measurement noise
- Six independent simulated trajectories
- First-order polynomial library
- Sampling interval of 0.01
- Random seed of 20
- Serial execution
- All four model discovery methods

## 8. Inspect Experimental Results

Generated output is located in:

```text
log/kosir_clean/
```

Locate the generated figures:

```bash
find log/kosir_clean -name "*.png"
```

On macOS, open the results directory:

```bash
open log/kosir_clean
```

The three main figures are:

- coefficients0.0.png: equation coefficient recovery
- complexityMSE.png: model complexity and simulation error
- AICMSE_Prediction.png: model selection and prediction error

Numerical summaries should also be inspected to verify that
individual model fits were successful.

## 9. Preserved Experimental Results

Selected results are committed to the repository under:

```text
results/
```

Raw experiment output under log/ is excluded from Git.

Each preserved experiment should include:

- Generated PNG figures
- Numerical summaries
- Command used to execute the experiment
- Source code commit hash

Use a unique --dir argument for new experiments to avoid
overwriting previous results.

## 10. Modifications to the Original Code

The following compatibility modifications were introduced:

- optimizer.py:
  Replace a mutable dataclass default with default_factory
  for Python 3.11 compatibility.

- main.py:
  Enable serial execution of the outer experiment loops when
  max_workers is set to 1, avoiding macOS multiprocessing
  compatibility issues.

- main.py and utils.py:
  Explicitly import SciencePlots and disable the external
  LaTeX requirement for plotting.

These changes are intended to address software compatibility,
rather than modify the underlying mathematical formulations.

## 11. Version Control and Reproducibility

The original authors' source code is identified by the Git tag:

```text
upstream-baseline
```

Our replication work is maintained on the branch:

```text
ds397-replication
```

Review modifications relative to the original implementation:

```bash
git diff upstream-baseline
```

Review our project commit history:

```bash
git log upstream-baseline..HEAD --oneline
```

## 12. Returning to the Project

After closing and reopening Terminal, dependencies do not
need to be reinstalled.

Navigate to the local repository and reactivate the environment:

```bash
source .venv311/bin/activate
```

To exit the virtual environment:

```bash
deactivate
```

## 13. Replication Status

- [x] Fork original repository
- [x] Establish original source code baseline
- [x] Configure Python 3.11 environment
- [x] Resolve Python compatibility issues
- [x] Resolve macOS multiprocessing issues
- [x] Resolve plotting compatibility issues
- [x] Execute noise-free Kosir experiment
- [ ] Validate exact numerical results
- [ ] Execute noise-free Michaelis-Menten experiment
- [ ] Complete measurement noise studies
- [ ] Complete sampling frequency studies
- [ ] Complete trajectory count studies
- [ ] Prepare video demonstration
- [ ] Complete presentation

## 14. Attribution

The original algorithms and synthetic reaction network
implementations were developed by the authors of the
reference paper.

This repository documents our academic replication,
software compatibility modifications, experimental
comparisons and extensions for DS397.
