namespace OAI.Demo.Left

theorem same : True := by
  trivial

theorem endpointDoesNotCloseNamespace : True := by
  let endpointValue := 1
  trivial

theorem afterEndpoint : True := by
  trivial

theorem multiline
    (n : Nat) : n = n := by
  rfl

protected theorem protected_result : True := by
  trivial

noncomputable section

@[simp] public theorem tagged : True := by
  trivial

theorem Nested.dotted : True := by
  trivial

theorem polymorphic.{u, v} {α : Sort u} {β : Sort v} : α → β → β := fun _ b => b

namespace Nested.Partial

theorem beforePartialEnd : True := by
  trivial

end Partial

theorem afterPartialEnd : True := by
  trivial

end Nested

namespace Nested.Full.Inner

theorem beforeFullEnd : True := by
  trivial

end Nested.Full.Inner

section outer
section inner

theorem nestedSectionEnd : True := by
  trivial

end inner
end outer

theorem afterNestedSections : True := by
  trivial

end

theorem afterSection : True := by
  trivial

private theorem hidden : True := by
  trivial

end OAI.Demo.Left
