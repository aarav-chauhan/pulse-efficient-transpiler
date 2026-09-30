from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import CommutativeCancellation, Optimize1qGatesDecomposition, Decompose
from .continuous_pass import ContinuousAngleOptimizer, RZZ_to_RZX, CX_to_RZX

__all__ = ["ContinuousAngleOptimizer", "RZZ_to_RZX", "optimize_pulse_efficient", "CX_to_RZX"]

def optimize_pulse_efficient(circuit):
  pipeline = PassManager([
    Decompose(),
    CommutativeCancellation(),

    ContinuousAngleOptimizer(),
    RZZ_to_RZX(),
    CX_to_RZX(),

    Optimize1qGatesDecomposition()
  ])

  return pipeline.run(circuit)
