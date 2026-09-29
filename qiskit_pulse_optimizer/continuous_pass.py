from qiskit import QuantumCircuit
from qiskit.transpiler.basepasses import TransformationPass
from qiskit.dagcircuit import DAGCircuit, DAGOpNode
from qiskit.circuit.library import RZXGate
from qiskit.converters import circuit_to_dag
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
      
      qargs = cx1.qargs
      mini_dag = DAGCircuit()
      for qubit in qargs:
        mini_dag.add_qubits(qubit)

      control_qubit = cx1.qargs[0]
      target_qubit = cx1.qargs[1]

      if gate_type == 'rz':
        mini_dag.apply_operation_back(HGate(), [target_qubit])
        mini_dag.apply_operation_back(RZXGate(theta), [control_qubit, target_qubit])
        mini_dag.apply_operation_back(HGate(), [target_qubit])
      elif gate_type == 'ry':
        mini_dag.apply_operation_back(SDGGate(), [target_qubit])
        mini_dag.apply_operation_back(RZXGate(theta), [control_qubit, target_qubit])
        mini_dag.apply_operation_back(SGate(), [target_qubit])
      elif gate_type == 'rx':
        mini_dag.apply_operation_back(RXGate(), [target_qubit])
      
      dag.substitute_node_with_dag(
        node=cx1,
        input_dag=mini_dag,
        wires=qargs
      )
                                            
      dag.remove_op_node(rotation_node)
      dag.remove_op_node(cx2)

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
        
      qargs = rzz_node.qargs
      mini_dag = DAGCircuit()
      for qubit in qargs:
        mini_dag.add_qubits(qubit)
      
      control_qubit = cx1.qargs[0]
      target_qubit = cx1.qargs[1]
      
      mini_dag.apply_operation_back(HGate(), [target_qubit])
      mini_dag.apply_operation_back(RZXGate(theta), [control_qubit, target_qubit])
      mini_dag.apply_operation_back(HGate(), [target_qubit])

      mini_dag = circuit_to_dag(mini_qc)
      dag.substitute_node_with_dag(
        node=rzz_node,
        input_dag=mini_dag,
        wires=qargs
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
        qargs = node.qargs
        mini_dag = DAGCircuit()
        for qubit in qargs:
          mini_dag.add_qubits(qubit)

        control_qubit = cx1.qargs[0]
        target_qubit = cx1.qargs[1]

        mini_dag.apply_operation_back(RZXGate(np.pi /2), [control_qubit, target_qubit])
        mini_dag.apply_operation_back(SDGGate(), [target_qubit])
        mini_dag.apply_operation_back(RXGate(-np.pi /2), [target_qubit])

        dag.substitute_node_with_dag(
          node = node,
          input_dag = mini_dag,
          wires = qargs
        )
    return dag
        
