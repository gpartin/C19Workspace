import LeanGravityDerivation.Stage2.Stencil
import LeanGravityDerivation.Stage2.C19Green
import LeanDirac.NativeVariation
import C19Core.Compatibility.VariationalTools
import C19Core.Extensions.Stencil

/- Regression checks for the 18 repeated cross-project fragments outside
   locked releases. For theorem pairs, rfl checks that the propositions
   are definitionally equal. It does not compare proof implementations. -/
namespace C19MigrationReview
noncomputable section

example : @LeanDirac.c19PhaseAngle =
    @Stage1Native.V2.c19PhaseAngle := rfl

example : @LeanDirac.c19Character =
    @Stage1Native.V2.c19Character := rfl

example : @LeanDirac.c19IntegerWeight =
    @LeanEinstein.Stage2.Stencil.c19IntegerWeight := rfl

example : @LeanDirac.c19_weight_is_integer_weight =
    @LeanEinstein.Stage2.Stencil.c19_weight_is_integer_weight := rfl

example : @LeanDirac.c19FirstMoment =
    @LeanEinstein.Stage2.Stencil.c19FirstMoment := rfl

example : @LeanDirac.c19SecondMoment =
    @LeanEinstein.Stage2.Stencil.c19SecondMoment := rfl

example : @LeanDirac.c19_first_moment_zero =
    @LeanEinstein.Stage2.Stencil.c19_first_moment_zero := rfl

example : @LeanDirac.c19_second_moment_isotropic =
    @LeanEinstein.Stage2.Stencil.c19_second_moment_isotropic := rfl

example : @LeanDirac.c19TransportSymbol =
    @Stage1Native.V2.c19TransportSymbol := rfl

example : @LeanDirac.normSq_one_sub_exp_I =
    @Stage1Native.V2.normSq_one_sub_exp_I := rfl

example : @LeanDirac.c19QuadraticSymbol =
    @Stage1Native.V2.c19QuadraticSymbol := rfl

example : @LeanDirac.c19_quadratic_symbol_is_phase_square_sum =
    @Stage1Native.V2.c19_quadratic_symbol_is_phase_square_sum := rfl

example : @LeanDirac.c19SpatialRemainder =
    @Stage1Native.V2.c19SpatialRemainder := rfl

example : @LeanDirac.c19_spatial_remainder_is_bond_error_sum =
    @Stage1Native.V2.c19_spatial_remainder_is_bond_error_sum := rfl

-- The reference potential uses two representations of the input data.
-- These checks apply only to that potential, independently of the flat action.
variable {S E : Type} [Fintype S] [Fintype E]

def state (q : LeanDirac.State S) : LeanEinstein.V37Substrate.State S :=
  ⟨q.psi, q.chi⟩

def bond (b : LeanDirac.Bond S) : Stage1Native.Bond S :=
  ⟨b.source, b.target, b.weight⟩

def grid (g : LeanDirac.C19Lattice S) : LeanEinstein.V37Substrate.C19Lattice S :=
  ⟨g.neighbor, g.neighbor_reverse⟩

variable (a : ℝ) (q v : LeanDirac.State S) (b : E → LeanDirac.Bond S)

example : LeanDirac.potential a q b =
    Stage1Native.potential a (state q) (bond ∘ b) := rfl

example (g : LeanDirac.C19Lattice S) : LeanDirac.c19Potential a q g =
    Stage1Native.c19Potential a (state q) (grid g) := rfl

example : LeanDirac.potentialFirstVariation a q v b =
    Stage1Native.potentialFirstVariation a (state q) (state v) (bond ∘ b) := rfl

example : LeanDirac.potential_hasDerivAt a q v b =
    Stage1Native.potential_hasDerivAt a (state q) (state v) (bond ∘ b) := rfl

end
end C19MigrationReview
