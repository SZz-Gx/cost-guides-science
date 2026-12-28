import Std

/-! Exact two-test calculations in machine-minutes. A failure rate is
    represented in twentieths. The gain at success is 60 and the loss is 120. -/
namespace Laboratory

def better (x y : Rat) : Rat := if x ≤ y then y else x
def one (f : Rat) := better 0 (15 - 6 * (15 - f))
def both (f c : Rat) := 15 - (40-f)*c/20

def batch (x y c : Rat) :=
  better 0 (better (one x - c) (better (one y - c) (15 - 2*c)))

def sequential (x y c : Rat) :=
  better 0 (better (one x - c) (better (one y - c) (better (both x c) (both y c))))

theorem agrees_for_every_fee (c : Rat) :
    batch 8 8 c = batch 12 4 c ∧ batch 8 8 c = better 0 (15-2*c) := by
  have x : one 8 = 0 := by decide +kernel
  have y : one 12 = 0 := by decide +kernel
  have z : one 4 = 0 := by decide +kernel
  simp only [batch, x, y, z]
  unfold better
  repeat' split
  all_goals grind

theorem opposite_decisions :
    batch 8 8 10 = 0 ∧ batch 12 4 10 = 0 ∧
    both 8 10 = -1 ∧ both 12 10 = 1 ∧
    sequential 8 8 10 = 0 ∧ sequential 12 4 10 = 1 := by decide +kernel

theorem thresholds :
    both 8 (75/8) = 0 ∧ both 12 (75/7) = 0 ∧ both 10 10 = 0 ∧
    both 10 9 = 3/2 ∧ batch 10 10 9 = 0 := by decide +kernel

theorem original_portfolio :
    (7+6 : Nat) = 13 ∧ 7+4+3 = 14 ∧ 6+4+2 = 12 ∧ 7+4 = 11 := by decide +kernel

end Laboratory
