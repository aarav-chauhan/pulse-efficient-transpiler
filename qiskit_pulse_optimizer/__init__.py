from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import CommutativeCancellation, Optimize1qGatesDecomposition, BasisTranslator
from .continuous_pass import ContinuousAngleOptimizer, RZZ_to_RZX, CX_to_RZX
from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as sel

__all__ = ["ContinuousAngleOptimizer", "RZZ_to_RZX", "optimize_pulse_efficient", "CX_to_RZX"]

base_primitives = [
    'cx', 'rx', 'ry', 'rz', 'h', 's', 'sdg', 'id',
    
    'u', 'u1', 'u2', 'u3', 'x', 'y', 'z',
    
    'measure', 'barrier', 'reset', 'delay'
]

def optimize_pulse_efficient(circuit):
  pipeline = PassManager([
    BasisTranslator(sel, base_primitives),
    CommutativeCancellation(),

    ContinuousAngleOptimizer(),
    RZZ_to_RZX(),
    CX_to_RZX(),

    Optimize1qGatesDecomposition()
  ])

  return pipeline.run(circuit)
