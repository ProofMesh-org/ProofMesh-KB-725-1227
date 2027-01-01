import PowerFree

#check OAI.QuarticPowerFree.allDegrees

example (f : Polynomial ℤ)
    (hirr : Irreducible (f.map (Int.castRingHom ℚ)))
    (hdegree : f.natDegree = 4)
    (hlocal : OAI.QuarticPowerFree.LocallyAdmissible f 2) :
    OAI.QuarticPowerFree.DensityStatement f 2 := by
  have hdeg : 4 ≤ f.natDegree := by omega
  simpa [hdegree] using
    OAI.QuarticPowerFree.allDegrees f hirr hdeg (by simpa [hdegree] using hlocal)

#print axioms OAI.QuarticPowerFree.allDegrees
