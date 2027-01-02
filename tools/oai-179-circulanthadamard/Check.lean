import CirculantHadamard

#check OAI.CirculantHadamard.exists_iff_order_one_or_four
#print axioms OAI.CirculantHadamard.exists_iff_order_one_or_four

#check OAI.CirculantHadamard.Barker.even_length_eq_two_or_four
#print axioms OAI.CirculantHadamard.Barker.even_length_eq_two_or_four

/- The first theorem rules out an order-8 real circulant Hadamard matrix. -/
example : ¬ OAI.CirculantHadamard.ExistsRealCirculantHadamard 8 := by
  intro h
  have horders :=
    (OAI.CirculantHadamard.exists_iff_order_one_or_four 8 (by omega)).mp h
  rcases horders with h1 | h4 <;> omega

/- Barker uses aperiodic autocorrelation; this excludes the positive even length 6 case. -/
example : ¬ ∃ h : Fin 6 → ℤ, OAI.CirculantHadamard.Barker.IsBarker h := by
  rintro ⟨h, hb⟩
  have hlength :=
    OAI.CirculantHadamard.Barker.even_length_eq_two_or_four h (by omega)
      (⟨3, rfl⟩ : Even 6) hb
  rcases hlength with h2 | h4 <;> omega
