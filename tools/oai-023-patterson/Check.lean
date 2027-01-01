import Patterson

#check OAI.CubicFirstMoment.patterson_firstMoment
#print axioms OAI.CubicFirstMoment.patterson_firstMoment

#check OAI.CubicFirstMoment.patterson_angularComparison
#print axioms OAI.CubicFirstMoment.patterson_angularComparison

#check OAI.CubicFirstMoment.patterson_angularCancellation
#print axioms OAI.CubicFirstMoment.patterson_angularCancellation

example : OAI.CubicFirstMoment.FirstMomentStatement :=
  OAI.CubicFirstMoment.patterson_firstMoment

example : OAI.CubicFirstMoment.AngularComparisonStatement :=
  OAI.CubicFirstMoment.patterson_angularComparison

example : OAI.CubicFirstMoment.AngularCancellationStatement :=
  OAI.CubicFirstMoment.patterson_angularCancellation

example :
    Asymptotics.IsLittleO Filter.atTop
      (fun X : ℝ => OAI.CubicFirstMoment.primeCutoffSum
        (fun p => OAI.CubicFirstMoment.theta 1 p *
          (OAI.CubicFirstMoment.gaussAtPrime p -
            ((OAI.CubicFirstMoment.cStar * OAI.CubicFirstMoment.norm p ^ (-1 / 6 : ℝ) : ℝ) : ℂ))) X)
      OAI.CubicFirstMoment.firstMomentScale := by
  exact OAI.CubicFirstMoment.patterson_angularComparison 1
