import Mathlib.NumberTheory.NumberField.Completion.FinitePlace

-- Reproduces the first API incompatibility in the pinned ERH source under
-- Lean 4.35.0 / Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679.
#check AddMonoid.fg_of_addGroup_fg
