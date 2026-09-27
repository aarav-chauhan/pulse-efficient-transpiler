import os
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from qiskit.circuit.library import QFT, QAOAAnsatz
from qiskit.circuit.random import random_circuit