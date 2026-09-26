import pytest
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from qiskit_pulse_optimizer import optimize_pulse_efficient

def test_empty_circuit():
  qc = QuantumCircuit(2)

  optimized_qc = optimize_pulse_efficient(qc)
  assert len(optimized_qc.data) == 0, "Error: Empty circuit generated unexpected operations"

def test_disconnected_qubits():
  qc = QuantumCircuit(4)
  qc.x(0)
  qc.h(2)
  
  try:
    optimized_qc = optimize_pulse_efficient(qc)
  except Exception as e:
    pytest.fail(f"Pipeline crashed on disconnected qubits with error: {e}")
    
  initial_matrix = Operator(qc)
  final_matrix = Operator(optimized_qc)
  assert initial_matrix.equiv(final_matrix), "Error: Diconnected qubit matrix altered."
  
def test_global_phase_preservation():
  qc = QuantumCircuit(1)
  qc.x(0)
  qc.global_phase = np.pi / 2
  optimized_qc = optimize_pulse_efficient(qc)
  assert np.isclose(qc.global_phase, optimized_qc.global_phase), "Error: Global phase was dropped during compression"
