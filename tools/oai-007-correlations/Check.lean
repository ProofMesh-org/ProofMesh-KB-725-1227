import OrdinaryCorrelations

open Filter OAI

section
open OrdinaryCorrelations

#check OAI.OrdinaryCorrelations.binary_corrected_elliott
#print axioms OAI.OrdinaryCorrelations.binary_corrected_elliott

example
    (f₁ f₂ : ℕ → ℂ) (hf₁ : OneBounded f₁) (hf₂ : OneBounded f₂)
    (hm₁ : Multiplicative f₁) (hm₂ : Multiplicative f₂)
    (hNP : UniformlyNonpretentious f₁ ∨ UniformlyNonpretentious f₂)
    (h₁ h₂ : ℕ) (hne : h₁ ≠ h₂) :
    Tendsto (shiftAverage f₁ f₂ h₁ h₂) atTop (nhds 0) :=
  OAI.OrdinaryCorrelations.binary_corrected_elliott f₁ f₂ hf₁ hf₂ hm₁ hm₂ hNP h₁ h₂ hne

end

section
open TwoPointCorrelations

#check OAI.OrdinaryTwoPointCorrelations.liouville_log_saving
#print axioms OAI.OrdinaryTwoPointCorrelations.liouville_log_saving

example :
    ∃ c : ℝ, 0 < c ∧ ∀ a₁ a₂ b₁ b₂ : ℕ,
      0 < a₁ → 0 < a₂ → a₁ * b₂ ≠ a₂ * b₁ →
      ∃ C : ℝ, 0 < C ∧ ∀ X : ℝ, 3 ≤ X →
        ‖affineSum liouville liouville a₁ a₂ b₁ b₂ ⌊X⌋₊‖ ≤
          C * X / Real.rpow (Real.log X) c :=
  OAI.OrdinaryTwoPointCorrelations.liouville_log_saving

#check OAI.OrdinaryTwoPointCorrelations.binary_corrected_elliott
#print axioms OAI.OrdinaryTwoPointCorrelations.binary_corrected_elliott

example :
    ∀ f₁ f₂ : ℕ → ℂ, Multiplicative f₁ → Multiplicative f₂ →
      OneBounded f₁ → OneBounded f₂ →
      (UniformlyNonpretentious f₁ ∨ UniformlyNonpretentious f₂) →
      ∀ h₁ h₂ : ℕ, h₁ ≠ h₂ →
        Tendsto (fun N : ℕ => correlationSum f₁ f₂ h₁ h₂ N / (N : ℂ)) atTop (nhds 0) :=
  OAI.OrdinaryTwoPointCorrelations.binary_corrected_elliott

#check OAI.OrdinaryTwoPointCorrelations.affine_corrected_elliott
#print axioms OAI.OrdinaryTwoPointCorrelations.affine_corrected_elliott

example :
    ∀ f₁ f₂ : ℕ → ℂ, Multiplicative f₁ → Multiplicative f₂ →
      OneBounded f₁ → OneBounded f₂ →
      (UniformlyNonpretentious f₁ ∨ UniformlyNonpretentious f₂) →
      ∀ a₁ a₂ b₁ b₂ : ℕ, 0 < a₁ → 0 < a₂ → a₁ * b₂ ≠ a₂ * b₁ →
        Tendsto (fun N : ℕ => affineSum f₁ f₂ a₁ a₂ b₁ b₂ N / (N : ℂ)) atTop (nhds 0) :=
  OAI.OrdinaryTwoPointCorrelations.affine_corrected_elliott

end
