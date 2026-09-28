import os
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from qiskit.circuit.library import QFT, QAOAAnsatz
from qiskit.circuit.random import random_circuit
from qiskit_pulse_optimizer import optimize_pulse_efficient

def load_credentials():
    if os.path.exists("benchmarks/.env"):
       with open("benchmarks/.env", "r") as f:
        for line in f:
            if line.startswith("IBM_API_TOKEN="):
                token = line.strip().split("=")[1].replace('"','').replace("'","")
                os.environ["IBM_QUANTUM_TOKEN"] = token
                break
    
    return os.environ.get("IBM_QUANTUM_TOKEN")

