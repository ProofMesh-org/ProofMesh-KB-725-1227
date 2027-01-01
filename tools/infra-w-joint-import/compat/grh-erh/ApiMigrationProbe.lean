import Mathlib.NumberTheory.NumberField.Completion.FinitePlace

open NumberField

-- Candidate replacement for the first missing Mathlib API used by the
-- pinned ERH dependency. This probe does not patch or alter upstream source.
example (K : Type*) [Field K] [NumberField K] : AddMonoid.FG (𝓞 K) :=
  AddGroup.fg_iff_addMonoid_fg.mp (inferInstance : AddGroup.FG (𝓞 K))
