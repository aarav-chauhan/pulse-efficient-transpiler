from qiskit.transpiler.basepasses import TransformationPass
from qiskit.dagcircuit import DAGCircuit
from qiskit.circuit.library import RZXGate
class continuousAngleOptimiser(TransformationPass):
  def __init__(self):
