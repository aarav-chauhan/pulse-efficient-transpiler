from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import CommutativeCancellation, Optimize1qGatesDecomposition
from .continous_pass import ContinuousAngleOptimizer, RZZToRZXConverter, CXToRZXConverter

_all__ = ["ContinuousAngleOptimizer", "RZZToRZXConverter", "optimize_pulse_efficient", "CXToRZXConverter"]

def optimize_pulse_effecient(circuit):
  pipeline = PassManager([
    CommutativeCancellation(),
    
    ContinuousAngleOptimizer(),
    RZZToRZXConverter(),
    CXToRZXConverter(),

    Optimize1qGatesDecomposition()
  ])

  return pipeline.run(circuit)
