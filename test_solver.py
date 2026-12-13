from aig import AIG
from solver import check_sat

aig = AIG()
a = aig.add_input("a")
b = aig.add_input("b")

# Test 1: Can (a AND b) be 1? -> SAT with a=1, b=1
and_out = aig.AND(a, b)
sat, env = check_sat(aig, and_out)
print("AND=1:", sat, env, "eval:", aig.eval_lit(and_out, env) if env else None)

# Test 2: Can (a AND (NOT a)) be 1? -> UNSAT (False)
contra = aig.AND(a, aig.NOT(a))
sat2, env2 = check_sat(aig, contra)
print("Contradiction=1:", sat2, env2)

# Test 3 (Stretch): Is there any input where ~(a & b) != (~a | ~b)? -> UNSAT
dm1 = aig.NOT(aig.AND(a, b))
dm2 = aig.OR(aig.NOT(a), aig.NOT(b))
mismatch = aig.XOR(dm1, dm2)
sat3, env3 = check_sat(aig, mismatch)
print("De Morgan mismatch=1:", sat3, env3)