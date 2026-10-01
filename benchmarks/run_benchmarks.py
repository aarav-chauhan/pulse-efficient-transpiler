import numpy as np
from qiskit import QuantumCircuit, transpile
import warnings
from qiskit.quantum_info import Operator, SparsePauliOp
from qiskit.circuit.library import QFT, QAOAAnsatz
from qiskit.circuit.random import random_circuit
from qiskit_pulse_optimizer import optimize_pulse_efficient

warnings.filterwarnings("ignore", category=DeprecationWarning)

def analyze_circuit_metrics(quantum_circuit: QuantumCircuit):
    qc = quantum_circuit
    ops = qc.count_ops()
    two_qubit_gates = ops.get("cx", 0) + ops.get("rzx", 0)
    return qc.depth(), two_qubit_gates

def calculate_theoretical_fidelity_rate(quantum_circuit: QuantumCircuit, baseline_multi_qubit_gate_error = 0.015):
    qc = quantum_circuit
    single_qubit_error = 0.00015 
    fidelity_rate = 1.0
    for instruction in qc.data:
        gate_name = instruction.operation.name
        if gate_name == "cx":
            fidelity_rate *= (1.0 - baseline_multi_qubit_gate_error)
        elif gate_name == "rzx":
            theta = float(instruction.operation.params[0])
            fractional_duration = min(abs(theta) / (np.pi / 2), 1.0)
            dynamic_error = baseline_multi_qubit_gate_error * fractional_duration
            fidelity_rate *= (1.0 - dynamic_error)
        elif gate_name in ['measure', 'barrier', 'reset', 'delay']:
            continue
        else:
            fidelity_rate *= (1.0 - single_qubit_error)
    depth_penalty_per_layer = 0.001 
    fidelity_rate *= (1.0 - depth_penalty_per_layer) ** qc.depth()
    return fidelity_rate

def evaluate_circuit(className: str, num_qubits: int, orig_circuit: QuantumCircuit):
    unrolled_baseline_circuit = transpile(
        orig_circuit, 
        basis_gates=['id', 'rz', 'sx', 'x', 'rzx'], 
        optimization_level=0
    )


    orig_depth, orig_2qubit_gates = analyze_circuit_metrics(unrolled_baseline_circuit)
    orig_matrix = Operator(unrolled_baseline_circuit)
    orig_fidelity_rate = calculate_theoretical_fidelity_rate(unrolled_baseline_circuit)
    
    opt_circuit = optimize_pulse_efficient(unrolled_baseline_circuit)
    opt_depth, opt_2qubit_gates = analyze_circuit_metrics(opt_circuit)
    opt_matrix = Operator(opt_circuit)
    opt_fidelity_rate = calculate_theoretical_fidelity_rate(opt_circuit)

    delta_depth = ((orig_depth - opt_depth)/orig_depth)*100 if orig_depth != 0 else 0
    delta_2qubitgates = ((orig_2qubit_gates - opt_2qubit_gates)/orig_2qubit_gates)*100 if orig_2qubit_gates != 0 else 0
    delta_fidelity_rate = (opt_fidelity_rate - orig_fidelity_rate)*100

    fidelity = str(orig_matrix.equiv(opt_matrix))
    delta_depth_str = f"{delta_depth:.3f}%"
    delta_2qubitgates_str = f"{delta_2qubitgates:.3f}%"
    delta_fidelity_rate_str = f"{delta_fidelity_rate:.3f}%"
    print(f"| {className:<20} | {num_qubits:<6} | {fidelity:<27} | {delta_depth_str:>11} | {delta_2qubitgates_str:>18} | {delta_fidelity_rate_str:>13} |")

def run_quantum_transpiler_benchmark():
    print("\n" + "="*114)
    print("TABLE I: TRANSPILER PASS ARCHITECTURAL PROFILE & HARDWARE-AWARE FIDELITY METRICS".center(114, '-'))
    print("="*114)
    print(f"| {'Benchmark Circuit':<20} | {'Qubits':<6} | {'Baseline matrix equivalence':<27} | {'Δ Depth(%)':<11} | {'Δ 2 Qubit gates(%)':<18} | {'Fidelity Gain(%)':<13} |")
    print(f"| {'-'*20} | {'-'*6} | {'-'*27} | {'-'*11} | {'-'*18} | {'-'*13} |")
    
    for num_qubits in range(3, 6):
        qft_circ = QFT(num_qubits=num_qubits, do_swaps=False).decompose()
        evaluate_circuit("QFT", num_qubits, qft_circ)

        pauli_strings = [f"{'I' * i}ZZ{'I' * (num_qubits - 2 - i)}" for i in range(num_qubits - 1)]
        cost_operator = SparsePauliOp(pauli_strings)
        qaoa_param_circ = QAOAAnsatz(cost_operator=cost_operator, reps=1).decompose()
        param_dict = {param: np.pi / 3 for param in qaoa_param_circ.parameters}
        qaoa_circ = qaoa_param_circ.assign_parameters(param_dict)
        evaluate_circuit("QAOA Ansatz", num_qubits, qaoa_circ)

        rand_circ = random_circuit(num_qubits=num_qubits, depth=3, max_operands=2, seed=2026)
        evaluate_circuit("Random Circuit", num_qubits, rand_circ)
    
    print("="*114 + "\n")

if __name__ == "__main__":
    run_quantum_transpiler_benchmark()
