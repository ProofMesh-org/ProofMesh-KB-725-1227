import LittlewoodFlatness

open Filter MeasureTheory
open scoped Topology

#check OAI.AsymptoticallyMinimalLittlewood.main
#print axioms OAI.AsymptoticallyMinimalLittlewood.main

#check OAI.AsymptoticallyMinimalLittlewoodFiniteFlatness.main
#print axioms OAI.AsymptoticallyMinimalLittlewoodFiniteFlatness.main

example (η : ℝ) (hη : 0 < η) :
    ∃ N₀ : ℕ, 1 ≤ N₀ ∧ ∀ N : ℕ, N₀ ≤ N →
      ∃ ε : Fin N → ℝ,
        OAI.AsymptoticallyMinimalLittlewood.IsRealSigning ε ∧
          ∀ z : ℂ, ‖z‖ = 1 →
            ‖OAI.AsymptoticallyMinimalLittlewood.littlewoodValue ε z‖ ≤
              (1 + η) * Real.sqrt N :=
  OAI.AsymptoticallyMinimalLittlewood.main η hη

example :
    ∃ ε : (N : ℕ) → Fin N → ℝ,
      (∀ N, OAI.AsymptoticallyMinimalLittlewoodFiniteFlatness.IsRealSigning (ε N)) ∧
        Tendsto
          (fun N : ℕ =>
            ∫ t : UnitAddCircle,
              Real.rpow
                |‖OAI.AsymptoticallyMinimalLittlewoodFiniteFlatness.littlewoodValue
                    (ε N) (fourier (1 : ℤ) t)‖ / Real.sqrt (N : ℝ) - 1|
                (2 : ℝ)
              ∂AddCircle.haarAddCircle)
          atTop (𝓝 (0 : ℝ)) := by
  obtain ⟨ε, hsign, hflat⟩ :=
    OAI.AsymptoticallyMinimalLittlewoodFiniteFlatness.main
  exact ⟨ε, hsign, hflat 2 (by norm_num)⟩
