namespace OAI.Demo.Left

theorem same : True := by
  trivial

theorem multiline
    (n : Nat) : n = n := by
  rfl

protected theorem protected_result : True := by
  trivial

private theorem hidden : True := by
  trivial

end OAI.Demo.Left
