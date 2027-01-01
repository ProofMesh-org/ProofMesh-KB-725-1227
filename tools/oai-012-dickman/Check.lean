import JointDickman

open Filter OAI.JointDickman
open scoped Topology

#check OAI.JointDickmanPaper.joint_law
#print axioms OAI.JointDickmanPaper.joint_law

#check OAI.JointDickmanPaper.increasing_order
#print axioms OAI.JointDickmanPaper.increasing_order

#check OAI.JointDickmanPaper.decreasing_order
#print axioms OAI.JointDickmanPaper.decreasing_order

example :
    Tendsto
      (realDensity (fun n =>
        (n.maxPrimeFac : ℝ) ≤ (n : ℝ) ^ (1 / 2 : ℝ) ∧
          ((n + 1).maxPrimeFac : ℝ) ≤ (n : ℝ) ^ (1 / 3 : ℝ)))
      atTop
      (𝓝 (OAI.Erdos970.NumberTheoryLean.Dickman.rho (1 / (1 / 2 : ℝ)) *
        OAI.Erdos970.NumberTheoryLean.Dickman.rho (1 / (1 / 3 : ℝ)))) :=
  OAI.JointDickmanPaper.joint_law (1 / 2 : ℝ) (1 / 3 : ℝ)
    (by norm_num) (by norm_num) (by norm_num) (by norm_num)

example :
    Tendsto (realDensity (fun n => n.maxPrimeFac < (n + 1).maxPrimeFac))
      atTop (𝓝 (1 / 2 : ℝ)) :=
  OAI.JointDickmanPaper.increasing_order

example :
    Tendsto (realDensity (fun n => (n + 1).maxPrimeFac < n.maxPrimeFac))
      atTop (𝓝 (1 / 2 : ℝ)) :=
  OAI.JointDickmanPaper.decreasing_order
