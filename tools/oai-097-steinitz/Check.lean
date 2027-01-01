import Steinitz

example : ∃ C : ℝ,
    OAI.EuclideanSteinitzBergstrom.SignedPrefixBound C ∧
    OAI.EuclideanSteinitzBergstrom.OrderingPrefixBound C :=
  OAI.EuclideanSteinitzBergstrom.main

example :
    ∃ C : ℝ, ∀ (d N : ℕ), 1 ≤ d → 1 ≤ N →
      ∀ (v : Fin N → OAI.EuclideanSteinitzBergstrom.Vector d),
        (∀ i, ‖v i‖ ≤ 1) →
        (∑ i, v i) = 0 →
        ∃ π : Equiv.Perm (Fin N), ∀ k : ℕ, k ≤ N →
          ‖∑ i ∈ Finset.univ.filter (fun i : Fin N => i.val < k), v (π i)‖ ≤
            C * Real.sqrt d := by
  obtain ⟨C, _, hOrdering⟩ := OAI.EuclideanSteinitzBergstrom.main
  exact ⟨C, hOrdering⟩

#check OAI.EuclideanSteinitzBergstrom.main
#check OAI.EuclideanSteinitzBergstrom.signedOrder_prefix_bound
#check OAI.EuclideanSteinitz.Filter.filtered_signed_prefixes
#print axioms OAI.EuclideanSteinitzBergstrom.main
