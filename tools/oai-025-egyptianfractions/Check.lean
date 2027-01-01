import EgyptianFractions

open OAI.Problem337

#check OAI.Problem337.egyptian_length_is_minimum
#print axioms OAI.Problem337.egyptian_length_is_minimum

#check OAI.Problem337.main_double_log_order
#print axioms OAI.Problem337.main_double_log_order

#check OAI.Problem337.one_expansions_finite_and_bounded
#print axioms OAI.Problem337.one_expansions_finite_and_bounded

#check OAI.Problem337.counting_double_log_order
#print axioms OAI.Problem337.counting_double_log_order

#check OAI.Problem337.exact_marker_padding
#print axioms OAI.Problem337.exact_marker_padding

#check OAI.Problem337.every_exact_marker_occurs
#print axioms OAI.Problem337.every_exact_marker_occurs

#check OAI.Problem337.quantitative_marked_length
#print axioms OAI.Problem337.quantitative_marked_length

#check OAI.Problem337.missing_denominator_semantics
#print axioms OAI.Problem337.missing_denominator_semantics

#check OAI.Problem337.prescribed_denominator_corollary
#print axioms OAI.Problem337.prescribed_denominator_corollary

#check OAI.ShortEgyptian.main
#print axioms OAI.ShortEgyptian.main

/- Explicit type ascriptions make changes to the public statements fail here. -/
example :
    ∀ a b : ℕ, 1 ≤ a → a < b →
      (∃ n : Fin (egyptianLength a b) → ℕ,
        IsEgyptianExpansion ((a : ℚ) / (b : ℚ)) n) ∧
      (∀ k : ℕ, (∃ n : Fin k → ℕ,
        IsEgyptianExpansion ((a : ℚ) / (b : ℚ)) n) →
        egyptianLength a b ≤ k) :=
  OAI.Problem337.egyptian_length_is_minimum

example :
    ∃ c1 c2 : ℝ, 0 < c1 ∧ 0 < c2 ∧ ∃ b0 : ℕ,
      ∀ b : ℕ, b0 ≤ b →
        c1 * Real.log (Real.log (b : ℝ)) ≤ (maxEgyptianLength b : ℝ) ∧
        (maxEgyptianLength b : ℝ) ≤ c2 * Real.log (Real.log (b : ℝ)) :=
  OAI.Problem337.main_double_log_order

example :
    (∀ k : ℕ, Set.Finite (OneExpansions k) ∧ F k ≤ k ^ (2 ^ k - 1)) ∧
    (∀ k : ℕ, ∀ n : Fin k → ℕ, IsOneExpansion n →
      ∀ i : Fin k, n i ≤ k ^ (2 ^ i.val)) :=
  OAI.Problem337.one_expansions_finite_and_bounded

example :
    ∃ c C : ℝ, 0 < c ∧ 0 < C ∧ ∃ k0 : ℕ,
      ∀ k : ℕ, k0 ≤ k →
        c * (k : ℝ) ≤ Real.log (Real.log (F k : ℝ)) ∧
        Real.log (Real.log (F k : ℝ)) ≤ C * (k : ℝ) :=
  OAI.Problem337.counting_double_log_order

example :
    ∀ r : ℕ, 3 ≤ r → ∀ n : Fin r → ℕ, IsOneExpansion n →
      ∀ m : ℕ, (∃ i : Fin r, n i = m) →
        ∃ n' : Fin (r + 1) → ℕ,
          IsOneExpansion n' ∧ ∃ i : Fin (r + 1), n' i = m :=
  OAI.Problem337.exact_marker_padding

example : ∀ m : ℕ, 2 ≤ m → ∃ k : ℕ, m ∈ D k :=
  OAI.Problem337.every_exact_marker_occurs

example :
    ∀ ε : ℝ, 0 < ε → ∃ mε : ℕ, 2 ≤ mε ∧
      ∀ m : ℕ, mε ≤ m →
        ∃ k : ℕ, ∃ n : Fin k → ℕ,
          IsOneExpansion n ∧ (∃ i : Fin k, n i = m) ∧
          (k : ℝ) ≤ (257 / Real.log 2 + ε) * Real.log (Real.log (m : ℝ)) :=
  OAI.Problem337.quantitative_marked_length

example :
    ∀ k : ℕ,
      Set.Finite (D k) ∧
      (∃ m : ℕ, m ∈ missingDenominators k) ∧
      2 ≤ v k ∧ v k ∉ D k ∧
      (∀ m : ℕ, 2 ≤ m → m < v k → m ∈ D k) ∧
      (1 ≤ k → v k ≤ 1 + k ^ (2 ^ (k - 1))) :=
  OAI.Problem337.missing_denominator_semantics

example :
    (∃ k0 : ℕ, ∀ k : ℕ, k0 ≤ k →
      Real.exp (Real.exp ((k : ℝ) / 600)) ≤ (v k : ℝ) ∧
      v k ≤ 1 + k ^ (2 ^ (k - 1))) ∧
    (Real.log 2 / 257 ≤ Filter.liminf prescribedSlope Filter.atTop ∧
      Filter.liminf prescribedSlope Filter.atTop ≤
        Filter.limsup prescribedSlope Filter.atTop ∧
      Filter.limsup prescribedSlope Filter.atTop ≤ Real.log 2) ∧
    (∀ c : ℝ, c < Real.log 2 / 257 → ∃ k0 : ℕ,
      ∀ k : ℕ, k0 ≤ k →
        Real.exp (Real.exp (c * (k : ℝ))) ≤ (v k : ℝ)) :=
  OAI.Problem337.prescribed_denominator_corollary

example :
    (∀ a b : ℕ, 1 ≤ a → a < b → ∃ ns : List ℕ, OAI.ShortEgyptian.IsExpansion a b ns) ∧
    ∃ c1 c2 : ℝ, 0 < c1 ∧ 0 < c2 ∧ ∃ b0 : ℕ, 2 ≤ b0 ∧
      ∀ b : ℕ, b0 ≤ b →
        c1 * Real.log (Real.log (b : ℝ)) ≤
          (OAI.ShortEgyptian.maxMinLength b : ℝ) ∧
        (OAI.ShortEgyptian.maxMinLength b : ℝ) ≤ c2 * Real.log (Real.log (b : ℝ)) :=
  OAI.ShortEgyptian.main

/- The prescribed-marker result instantiated at m = 2. -/
example : ∃ k : ℕ, 2 ∈ D k :=
  OAI.Problem337.every_exact_marker_occurs 2 (by norm_num)
