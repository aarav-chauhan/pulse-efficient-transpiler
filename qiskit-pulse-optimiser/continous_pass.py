from qiskit import QuantumCircuit
from qiskit.transpiler.basepasses import TransformationPass
from qiskit.dagcircuit import DAGCircuit
from qiskit.converters import circuit_to_dag, dag_to_circuit
import qiskit.circuit.library 

class continuousAngleOptimiser(TransformationPass):
  def __init__(self):
    super().__init__()
  
  def run(self, quantum_circuit: QuantumCircuit):
    blocks_to_replace=[]
    visited=set()
    dag= circuit_to_dag(quantum_circuit)
    for node in dag.topological_op_nodes():
      if node in visited or node.name not in ['rx', 'ry', 'rz']:
        continue

      target_qubit = node.qargs[0]
      gate_type = node.name
      
      predecessor=list(dag.predecessors(node))
      successor=list(dag.successors(node))
      
      cx1_node=None
      cx2_node=None
        
      for pred in predecessor:
        if pred.op.name=='cx' and target_qubit in pred.qargs:
          cx1_node=pred
          break
      for succ in successor:
        if succ.op.name=='cx' and target_qubit in succ.qargs:
          cx2_node=succ
          break
        

          
      
      
      
