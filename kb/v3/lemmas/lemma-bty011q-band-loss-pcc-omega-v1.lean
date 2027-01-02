namespace Formal

def bandDebit (e h : Int) : Int := e + 200*h

theorem BandLoss : (∀ n x y z e h : Int, 1007*n ≤ 1000000*x + e → 5000*y ≤ 4*n + h → x ≤ y + z → 207*n ≤ 1000000*z + Formal.bandDebit e h) := by
  intro n x y z e h hx hy hz
  unfold Formal.bandDebit
  omega

end Formal
