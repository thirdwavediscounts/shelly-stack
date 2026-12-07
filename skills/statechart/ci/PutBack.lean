namespace PutBack

def comps (kept judged : Nat) : Nat := kept + judged

theorem judged_never_lost (kept judged : Nat) : comps kept judged ≥ judged := by
  cases kept with
  | zero => simp [comps]
  | succ k => sorry

end PutBack
