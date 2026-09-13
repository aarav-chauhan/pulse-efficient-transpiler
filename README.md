# continuous-angle-rotation-transpiler

A custom Qiskit transpiler extension that utilizes hardware-native Cross-Resonance (\(R_{ZX}\)) gates to optimize and simplify parametric quantum circuits.

## 🚀 Key Features

* **Continuous Angle Optimization:** Automatically scans and simplifies clusters of continuous parametric rotations.
* **Ising Block Swaps:** Recursively detects heavy multi-qubit \(R_{ZZ}\) blocks and converts them into pulse-efficient structures.
* **CX-to-RZX Resynthesis:** Surgically translates standard \(CX\) (CNOT) gates into a primitive cross-resonance template using index-mapped block replacement (`replace_block_with_op`).
* **Cooperative Pipeline Execution:** Operates as a Level 2/3 hybrid transpilation matrix, feeding multi-qubit structural transformations directly into Qiskit's core single-qubit compression engine (`Optimize1qGatesDecomposition`) to wipe out residue single-qubit gates.

---

## ⚙️ Installation

To install this package locally in editable development mode, clone the repository, navigate to the root directory, and run:

```bash
pip install -e .
```

To install the optional dependencies required for testing:

```bash
pip install -e ".[test]"
```

---

## 💻 Quick Start

You can compile any standard Qiskit circuit through the pulse-efficient pipeline with a single function call:

```python
from qiskit.circuit import QuantumCircuit
from continuous_angle_rotation_transpiler import optimize_pulse_efficient

# 1. Build an unoptimized target circuit
qc = QuantumCircuit(2)
qc.cx(0, 1)

# 2. Compile directly through the custom pipeline 
optimized_qc = optimize_pulse_efficient(qc)

# The circuit is now recompiled into cross-resonance and virtual-Z primitives!
print(optimized_qc)
```

---

## 🧪 Running Tests

To verify that all custom transpilation passes match the structural requirements and handle DAG graph mutations without breaking, run the test suite using `pytest`:

```bash
pytest tests/
```
