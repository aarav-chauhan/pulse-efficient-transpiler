from qiskit import QuantumCircuit
from qiskit.transpiler.basepasses import TransformationPass
from qiskit.dagcircuit import DAGCircuit, DAGOpNode
from qiskit.circuit.library import RZXGate, RXGate, RYGate, RZGate, HGate, SGate, SdgGate, CXGate
from qiskit.converters import circuit_to_dag
import numpy as np

class ContinuousAngleOptimizer(TransformationPass):
  def __init__(self):
    super().__init__()
  
  def run(self, dag: DAGCircuit):
    new_dag = DAGCircuit()
    for qreg in dag.qregs.values():
      new_dag.add_qreg(qreg)
    for creg in dag.cregs.values():
      new_dag.add_creg(creg)
    
    new_dag.global_phase = dag.global_phase

    qubit_map = {old_q: new_q for old_q, new_q in zip(dag.qubits, new_dag.qubits)}
    clbit_map = {old_c: new_c for old_c, new_c in zip(dag.clbits, new_dag.clbits)}
    
    op_nodes = list(dag.topological_op_nodes())
    blocks_to_replace = {}
    visited = set()

    for node in op_nodes:
      if node in visited or node.name not in ['rx', 'ry', 'rz']:
        continue
    
      qubit = node.qargs[0]
      gate_type = node.name
          
      predecessor = list(dag.op_predecessors(node))
      successor = list(dag.op_successors(node))
      
      # DIAGNOSTIC PRINT: Inspect what the compiler actually sees
      print(f"Found rotation node: {gate_type} on qubit {qubit}")
      print(f"  -> Predecessors: {[p.name for p in predecessor]}")
      print(f"  -> Successors: {[s.name for s in successor]}")    
      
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
          
      if cx1 and cx2 and cx1.qargs == cx2.qargs and cx1 not in visited and cx2 not in visited:
        blocks_to_replace[cx1] = (node, cx2, gate_type)
        visited.update([cx1, node, cx2])
      
    for node in op_nodes:
      if node in visited:
        if node in blocks_to_replace:
          rotation_node, cx2, gate_type = blocks_to_replace[node]

          theta = rotation_node.op.params[0] if isinstance(rotation_node.op.params, list) else rotation_node.op.params

          control_q = qubit_map[node.qargs[0]]
          target_q = qubit_map[node.qargs[1]]

          is_on_control_qubit = (rotation_node.qargs[0] == node.qargs[0])

          if gate_type == "rz":
            if not is_on_control_qubit:
              new_dag.apply_operation_back(HGate(), [target_q])
              new_dag.apply_operation_back(RZXGate(theta), [control_q, target_q])
              new_dag.apply_operation_back(HGate(), [target_q])
            else:
              new_dag.apply_operation_back(RZGate(theta), [control_q])
          elif gate_type == "ry":
            if not is_on_control_qubit:
              new_dag.apply_operation_back(SdgGate(), [target_q])
              new_dag.apply_operation_back(RZXGate(theta), [control_q, target_q])
              new_dag.apply_operation_back(SGate(), [target_q])
            else:
              new_dag.apply_operation_back(CXGate(), [control_q, target_q])
              new_dag.apply_operation_back(RYGate(theta), [control_q])
              new_dag.apply_operation_back(CXGate(), [control_q, target_q])
          elif gate_type == "rx":
            if not is_on_control_qubit:
              new_dag.apply_operation_back(RXGate(theta), [target_q])
            else:
              new_dag.apply_operation_back(CXGate(), [control_q, target_q])
              new_dag.apply_operation_back(RXGate(theta), [control_q])
              new_dag.apply_operation_back(CXGate(), [control_q, target_q])
        
        continue

      
      new_qargs = [qubit_map[q] for q in node.qargs]
      new_cargs = [clbit_map[c] for c in node.cargs]
      new_dag.apply_operation_back(node.op, new_qargs, new_cargs)

    return new_dag


class RZZ_to_RZX(TransformationPass):
  def __init__(self):
    super().__init__()
    
  def run(self, dag: DAGCircuit):
    new_dag = DAGCircuit()
    for qreg in dag.qregs.values(): 
      new_dag.add_qreg(qreg)
    for creg in dag.cregs.values(): 
      new_dag.add_creg(creg)
    
    new_dag.global_phase = dag.global_phase

    qubit_map = {old_q: new_q for old_q, new_q in zip(dag.qubits, new_dag.qubits)}
    clbit_map = {old_c: new_c for old_c, new_c in zip(dag.clbits, new_dag.clbits)}
    
    for node in dag.topological_op_nodes():
      new_qargs = [qubit_map[q] for q in node.qargs]
      new_cargs = [qubit_map[q] for q in node.cargs]

      if node.name == 'rzz':
        theta = node.op.params[0] if isinstance(node.op.params, list) else node.op.params
        new_dag.apply_operation_back(HGate(), [new_qargs[1]])
        new_dag.apply_operation_back(RZXGate(theta), [new_qargs[0], new_qargs[1]])
        new_dag.apply_operation_back(HGate(), [new_qargs[1]])
        continue
      else:
        new_dag.apply_operation_back(node.op, new_qargs, new_cargs)
    
    return new_dag


class CX_to_RZX(TransformationPass):
  def __init__(self):
    super().__init__()

  def run(self, dag:DAGCircuit):
    new_dag = DAGCircuit()

    for qreg in dag.qregs.values(): 
      new_dag.add_qreg(qreg)
    for creg in dag.cregs.values(): 
      new_dag.add_creg(creg)
    
    new_dag.global_phase = dag.global_phase

    qubit_map = {old_q: new_q for old_q, new_q in zip(dag.qubits, new_dag.qubits)}
    clbit_map = {old_c: new_c for old_c, new_c in zip(dag.clbits, new_dag.clbits)}

    for node in dag.topological_op_nodes():
      new_qargs = [qubit_map[q] for q in node.qargs]
      new_cargs = [clbit_map[c] for c in node.cargs]
            
      if node.name == 'cx':
        new_dag.apply_operation_back(RZXGate(np.pi /2), [new_qargs[0], new_qargs[1]])
        new_dag.apply_operation_back(SdgGate(), [new_qargs[0]])
        new_dag.apply_operation_back(RXGate(-np.pi /2), [new_qargs[1]])
      else:
        new_dag.apply_operation_back(node.op, new_qargs, new_cargs)
    
    return new_dag
