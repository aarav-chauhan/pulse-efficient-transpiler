from qiskit import QuantumCircuit
from qiskit.transpiler.basepasses import TransformationPass
from qiskit.dagcircuit import DAGCircuit
from qiskit.converters import circuit_to_dag, dag_to_circuit
from qiskit.circuit.library import RZXGate, HGate, SGate, SdgGate 

class ContinuousAngleOptimiser(TransformationPass):
  def __init__(self):
    super().__init__()
  
  def run(self, quantum_circuit: QuantumCircuit):
    blocks_to_replace = []
    visited = set()
    dag= circuit_to_dag(quantum_circuit)
    for node in dag.topological_op_nodes():
      if node in visited or node.name not in ['rx', 'ry', 'rz']:
        continue

      qubit = node.qargs[0]
      gate_type = node.name
      
      predecessor = list(dag.predecessors(node))
      successor = list(dag.successors(node))
      
      cx1 = None
      cx2 = None
        
      for pred in predecessor:
        if pred.op.name=='cx' and qubit in pred.qargs:
          cx1=pred
          break
      for succ in successor:
        if succ.op.name=='cx' and qubit in succ.qargs:
          cx2=succ
          break
      
      if cx1 and cx2:
        if cx1.qargs == cx2.qargs:
          if cx1 not in visted and cx2 not in visted:
            blocks_to_replace.append((cx1, node, cx2, gate_type))
            visited.update([cx1_node, node, cx2_node])
            
    for cx1, rotation_node, cx2, gate_type in blocks_to_replace:
      if isinstance(rotation_node.op.params, list):
        theta = rotation_node.op.params[0] 
      else:
        theta = rotation_node.op.params
      
      mini_qc = QuantumCircuit(len(cx1.qargs))
      wire_pos_map = {qb: ix for ix, qb in enumerate(cx1.qargs)}
      control = 0
      target = 1
      if gate_type == 'rz':
        mini_qc.append(RZXGate(-1*theta), [control, target])
      elif gate_type == 'ry':
        mini_qc.append(HGate(), [target])
        mini_qc.append(RZXGate(theta), [control, target])
        mini_qc.append(HGate(), [target])
      elif gate_type == 'rx':
        mini_qc.append(SdgGate(), [target])
        mini_qc.append(HGate(), [target])
        mini_qc.append(RZXGate(theta), [control, target])
        mini_qc.append(HGate(), [target])
        mini_qc.append(SGate(), [target])
      
      dag.replace_block_with_op(
        node_block = [cx1, rotation_node, cx2],
        op = mini_qc.to_gate(),
        wire_pos_map = wire_pos_map,
        cycle_check = False
      )
      
    optimised_circuit=dag_to_circuit(dag)
    return optimised_circuit
      
        
      
