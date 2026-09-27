import pytest
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from qiskit_pulse_optimizer import optimize_pulse_efficient

def test_bell_state1_equivalence():
  qc = QuantumCircuit(2)
  qc.h(0)
  qc.cx(0,1)

  initial_matrix = Operator(qc)
  optimized_qc = optimize_pulse_efficient(qc)
  final_matrix = Operator(optimized_qc)
  
  assert initial_matrix.equiv(final_matrix), "Fidelity Error : Bell State logic altered."

def test_bell_state2_equivalence():
  qc = QuantumCircuit(2)
  qc.h(0)
  qc.cx(1,0)

  initial_matrix = Operator(qc)
  optimized_qc = optimize_pulse_efficient(qc)
  final_matrix = Operator(optimized_qc)
  
  assert initial_matrix.equiv(final_matrix), "Fidelity Error : Bell State logic altered."

def test_parametric_rzz_cluster_equivalence():
  qc = QuantumCircuit(2)
  qc.h(0)
  qc.rz(0.1234, 0)
  qc.cx(0,1)
  qc.rz(0.5678, 1)
  qc.cx(0,1)
  qc.rx(np.pi / 4, 0)

  initial_matrix = Operator(qc)
  optimized_qc = optimize_pulse_efficient(qc)
  final_matrix = Operator(optimized_qc)
  
  assert initial_matrix.equiv(final_matrix), "Fidelity Error : Parametric RZZ block logic altered."

def test_ghz_state_three_qubits():
  qc = QuantumCircuit(3)
  qc.h(0)
  qc.cx(0,1)
  qc.cx(1,2)

  initial_matrix = Operator(qc)
  optimized_qc = optimize_pulse_efficient(qc)
  final_matrix = Operator(optimized_qc)

  assert initial_matrix.equiv(final_matrix), "Fidelity Error : 3-Qubit GHZ State topology broken."
