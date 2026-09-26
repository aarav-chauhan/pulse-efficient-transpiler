from qiskit import QuantumCircuit
from qiskit.transpiler.basepasses import TransformationPass
from qiskit.dagcircuit import DAGCircuit, DAGOpNode
from qiskit.circuit.library import RZGate, RZXGate, HGate, SGate, SdgGate 
import numpy as np

class ContinuousAngleOptimizer(TransformationPass):
  def __init__(self):
    super().__init__()
  
  def run(self, dag: DAGCircuit):
    blocks_to_replace = []
    visited = set()
    for node in dag.topological_op_nodes():
      if node in visited or node.name not in ['rx', 'ry', 'rz']:
        continue

      qubit = node.qargs[0]
      gate_type = node.name
      
      predecessor = list(dag.op_predecessors(node))
      successor = list(dag.op_successors(node))
      
      cx1 = None
      cx2 = None
        
      for pred in predecessor:
        if pred.name=='cx' and qubit in pred.qargs:
          cx1=pred
          break
      for succ in successor:
        if succ.name=='cx' and qubit in succ.qargs:
          cx2=succ
          break
      
      if cx1 and cx2:
        if cx1.qargs == cx2.qargs:
          if cx1 not in visited and cx2 not in visited:
            blocks_to_replace.append((cx1, node, cx2, gate_type))
            visited.update([cx1, node, cx2])
            
    for cx1, rotation_node, cx2, gate_type in blocks_to_replace:
      if isinstance(rotation_node.op.params, list) and len(rotation_node.op.params)>0:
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
    return dag

class RZZ_to_RZX(TransformationPass):
  def __init__(self):
    super().__init__()
    
  def run(self, dag: DAGCircuit):
    blocks_to_replace = []
    visited = set()
    for node in dag.topological_op_nodes():
      if node in visited or node.name!='rzz':
        continue
        
      blocks_to_replace.append(node)
      visited.add(node)
    
    for rzz_node in blocks_to_replace:
      if isinstance(rzz_node.op.params, list) and len(rzz_node.op.params) > 0:
        theta = rzz_node.op.params[0]
      else:
        theta = rzz_node.op.params
        
      mini_qc = QuantumCircuit(len(rzz_node.qargs))
      wire_pos_map = {qb: ix for ix, qb in enumerate(rzz_node.qargs)}
      
      control = 0
      target = 1
      
      mini_qc.append(HGate(), [target])
      mini_qc.append(RZXGate(theta), [control, target])
      mini_qc.append(HGate(), [target])
      
      dag.replace_block_with_op(
        node_block=[rzz_node],
        op=mini_qc.to_gate(),
        wire_pos_map=wire_pos_map,
        cycle_check=False
        )
    
    return dag

class CX_to_RZX(TransformationPass):
  def __init__(self):
    super().__init__()

  def run(self, dag:DAGCircuit):
    blocks_to_replace = []
    visited = set()
    for node in dag.topological_op_nodes():
      if node in visited or node.name not in ['cx']:
        continue
      if node.name=='cx':
        control_qubit = node.qargs[0]
        target_qubit = node.qargs[1]
        
        mini_qc = QuantumCircuit(len(node.qargs))
        wire_pos_map = {qb: ix for ix, qb in enumerate(node.qargs)}
        control = 0
        target = 1
        mini_qc.append(HGate(), [target])
        mini_qc.append(RZXGate(np.pi / 2), [control, target])
        mini_qc.append(RZGate(-np.pi / 2), [control])
        mini_qc.append(RZGate(np.pi / 2), [target])
        mini_qc.append(HGate(), [target])
        dag.replace_block_with_op(
          node_block = [node],
          op = mini_qc.to_gate(),
          wire_pos_map = wire_pos_map,
          cycle_check = False
        )
    return dag
        
