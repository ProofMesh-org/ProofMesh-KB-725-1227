import ErdosReciprocal

#check OAI.Erdos3.manuscriptReciprocalProgressionTheorem

example (A : Set ℕ) (hA : ¬ Summable (OAI.Erdos3.reciprocalTerm A)) (k : ℕ) :
    OAI.Erdos3.HasAP A k :=
  OAI.Erdos3.manuscriptReciprocalProgressionTheorem A hA k

private theorem prime_reciprocalTerm_eq_indicator :
    OAI.Erdos3.reciprocalTerm {n : ℕ | n.Prime} =
      Set.indicator {n : ℕ | n.Prime} (fun n : ℕ => (1 : ℝ) / n) := by
  funext n
  by_cases hn : n.Prime
  · simp [OAI.Erdos3.reciprocalTerm, Set.indicator, hn, hn.ne_zero, one_div]
  · simp [OAI.Erdos3.reciprocalTerm, Set.indicator, hn, one_div]

private theorem prime_reciprocalTerm_not_summable :
    ¬ Summable (OAI.Erdos3.reciprocalTerm {n : ℕ | n.Prime}) := by
  rw [prime_reciprocalTerm_eq_indicator]
  exact not_summable_one_div_on_primes

theorem primes_have_arbitrary_length_AP (k : ℕ) :
    OAI.Erdos3.HasAP {n : ℕ | n.Prime} k :=
  OAI.Erdos3.manuscriptReciprocalProgressionTheorem
    {n : ℕ | n.Prime} prime_reciprocalTerm_not_summable k

example : OAI.Erdos3.HasAP {n : ℕ | n.Prime} 3 :=
  primes_have_arbitrary_length_AP 3

#print axioms OAI.Erdos3.manuscriptReciprocalProgressionTheorem
#print axioms primes_have_arbitrary_length_AP
