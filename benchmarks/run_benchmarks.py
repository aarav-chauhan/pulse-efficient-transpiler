import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from qiskit.circuit.library import QFT, QAOAAnsatz
from qiskit.circuit.random import random_circuit
from qiskit_pulse_optimizer import optimize_pulse_efficient

def analyze_circuit_metrics(quantum_circuit: QuantumCircuit):
    qc = quantum_circuit
    ops = qc.count_ops()
    two_qubit_gates = ops.get("cx", 0) + ops.get("rzx", 0)
    return qc.depth(), two_qubit_gates

def calculate_theoretical_fidelity_rate(quantum_circuit: QuantumCircuit, baseline_multi_qubit_gate_error = 0.015):
    qc = quantum_circuit
    fidelity_rate = 1.0
    for instruction in qc.data:
        gate_name = instruction.operation.name
        if gate_name == "cx":
            fidelity_rate *= (1.0 - baseline_cnot_error)
        if gate_name == "rzx":
            theta = float(instruction.operation.params[0])
            fractional_duration = min(abs(theta) / (np.pi / 2), 1.0)
            dynamic_error = baseline_multi_qubit_gate_error * fractional_duration
            fidelity_rate *= (1.0 - dynamic_error)

        return fidelity_rate

def evaluate_circuit(className: str, num_qubits: int, orig_circuit: QuantumCircuit):
    orig_depth, orig_2qubit_gates = analyze_circuit_metrics(orig_circuit)
    orig_matrix = Operator(orig_circuit)
    orig_fidelity_rate = calculate_theoretical_fidelity_rate(orig_circuit)
    
    opt_circuit = optimize_pulse_efficient(orig_circuit)
    opt_depth, opt_2qubit_gates = analyze_circuit_metrics(opt_circuit)
    opt_matrix = Operator(opt_circuit)
    opt_fidelity_rate = calculate_theoretical_fidelity_rate(opt_circuit)

    fidelity = orig_matrix.equiv(opt_matrix)
    delta_depth = orig_depth - opt_depth
    delta_2qubitgates = orig_2qubit_gates - opt_2qubit_gates
    delta_fidelity_rate = opt_fidelity_rate - orig_fidelity_rate
    return [className, num_qubits, fidelity, delta_depth, delta_2qubitgates, delta_fidelity_rate]

def run_quantum_compiler_benchmark():
    for num_qubits in range(3, 6):
        qft_circ = QFT(num_qubits=num_qubits, do_swaps=False).decompose()
        data_QFT = evaluate_circuit_instance("QFT", num_qubits, qft_circ)

        qaoa_circ = QAOAAnsatz(cost_operator=None, reps=1, num_qubits=num_qubits).decompose()
        data_QAOA = evaluate_circuit_instance("QAOA Ansatz", num_qubits, qaoa_circ)

        rand_circ = random_circuit(num_qubits=num_qubits, depth=3, max_operands=2, seed=42)
        data_randomCircuit = evaluate_circuit_instance("Random Circuit", num_qubits, rand_circ)

