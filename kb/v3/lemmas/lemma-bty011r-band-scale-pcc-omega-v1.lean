namespace Formal

def bandDebit (e h : Int) : Int := e + 200*h

theorem BandScale : (∀ n z t u v : Int, 207*n ≤ 1000000*z + u → t ≤ 3*n + v → 69*t ≤ 1000000*z + u + 69*v) := by
  intro n z t u v hz ht
  omega

end Formal
