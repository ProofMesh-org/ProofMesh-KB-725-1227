import TriangularHilbert

open MeasureTheory
open OAI.TriangularHilbert
open scoped ENNReal NNReal

example : ∃ C : ℝ≥0, ∀ F G : Plane → ℂ,
    MemLp F 3 volume → MemLp G 3 volume →
    (∀ᵐ z : Plane, GoodPoint F G z) ∧
    AEMeasurable (maximal F G) volume ∧
    maximalNorm F G ≤ (C : ℝ≥0∞) * eLpNorm F 3 volume * eLpNorm G 3 volume :=
  OAI.TriangularHilbert.main_estimate

example (F G : Plane → ℂ) (hF : MemLp F 3 volume) (hG : MemLp G 3 volume) :
    (∀ᵐ z : Plane, GoodPoint F G z) ∧
    AEMeasurable (maximal F G) volume ∧
    ∃ C : ℝ≥0,
      maximalNorm F G ≤ (C : ℝ≥0∞) * eLpNorm F 3 volume * eLpNorm G 3 volume := by
  obtain ⟨C, hC⟩ := OAI.TriangularHilbert.main_estimate
  obtain ⟨hgood, hmeasurable, hbound⟩ := hC F G hF hG
  exact ⟨hgood, hmeasurable, C, hbound⟩

#check OAI.TriangularHilbert.main_estimate
#print axioms OAI.TriangularHilbert.main_estimate
