/-
Run in the proposed LeanPool checkout. Loading the cards together catches
duplicate public declarations while checking the historical compatibility API.
-/

module

public import LeanPool.C19Core
public import LeanPool.C19Core.Imports
public import LeanPool.LatticeDiracDerivation
public import LeanPool.LatticeDiracDerivation.Imports
public import LeanPool.C19Maxwell.Carrier

#check Stage1Native.Bond
#check Stage1Native.kinetic
#check Stage1Native.scalarC19Laplacian_equivariant
#check LeanGauge.advance_reverse
#check LeanEinstein.Stage1.equations_of_motion
#check LeanEinstein.Stage1.InfiniteDynamics.unique_run
#check LeanEinstein.Stage1.vacuum_euler_step
#check LeanDirac.complete_dirac_derivation
#check C19Core.CoarseGraining.full_vector_convergence

example (u v : Stage1Native.C3) : Stage1Native.c3RealPair u v = LeanDirac.c3RealPair u v :=
  rfl
