from qiskit.transpiler.basepasses import TransformationPass
from qiskit.dagcircuit import DAGCircuit
from qiskit.circuit.library import RZXGate
class continuousAngleOptimiser(TransformationPass):
  def __init__(self):
    super().__init__()
  
  def run(self, dag: DAGCircuit):
    blocks_to_replace=[]
    
    for node in dag.topological_op_nodes():
      qargs= node.qargs
      
