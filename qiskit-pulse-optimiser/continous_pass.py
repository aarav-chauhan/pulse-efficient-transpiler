from qiskit import QuantumCircuit
from qiskit.transpiler.basepasses import TransformationPass
from qiskit.dagcircuit import DAGCircuit
from qiskit.converters import circuit_to_dag, dag_to_circuit
from qiskit.circuit.library import RZXGate
class continuousAngleOptimiser(TransformationPass):
  def __init__(self):
    super().__init__()
  
  def run(self, quantum_circuit: QuantumCircuit):
    dag= circuit_to_dag(quantum_circuit)
    blocks_to_replace=[]
    visited=set()
    
    for node in dag.topological_op_nodes():
      if node in visited or node!='cx':
        continue
      
      qargs= node.qargs
      
      
