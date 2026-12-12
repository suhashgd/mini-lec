from aig import AIG


def build_full_adder(aig: AIG, a: int, b: int, cin: int):
    # Sum = a ^ b ^ cin
    a_xor_b = aig.XOR(a, b)
    sum_out = aig.XOR(a_xor_b, cin)

    # Carry-out Form 1: Sum-of-Products -> (a & b) | (b & cin) | (a & cin)
    cout_sop = aig.OR(aig.OR(aig.AND(a, b), aig.AND(b, cin)), aig.AND(a, cin))

    # Carry-out Form 2: Factored XOR -> (a & b) | (cin & (a ^ b))
    # Notice: (a & b) and (a ^ b) were ALREADY created above!
    cout_factored = aig.OR(aig.AND(a, b), aig.AND(cin, a_xor_b))

    return sum_out, cout_sop, cout_factored


if __name__ == "__main__":
    aig = AIG()
    a = aig.add_input("a")
    b = aig.add_input("b")
    cin = aig.add_input("cin")

    sum_out, cout_sop, cout_factored = build_full_adder(aig, a, b, cin)

    print("=== 1-Bit Full Adder AIG Stats ===")
    print(f"Total AND gates allocated : {len(aig.gates)}")
    print(f"sum literal               : {sum_out}")
    print(f"cout (SOP) literal        : {cout_sop}")
    print(f"cout (Factored) literal   : {cout_factored}")
    print(f"Are cout_sop and cout_factored structurally identical? {cout_sop == cout_factored}")

    print("\n=== Testing Functional Equivalence of Carry-Out Implementations ===")
# Test all 8 input combinations (000 to 111)
    for a_val in [0, 1]:
        for b_val in [0, 1]:
            for cin_val in [0, 1]:
                env = {"a": a_val, "b": b_val, "cin": cin_val}

                s = aig.eval_lit(sum_out, env)
                c1 = aig.eval_lit(cout_sop, env)
                c2 = aig.eval_lit(cout_factored, env)

                assert c1 == c2, f"Mismatch at {env}: {c1} != {c2}"
                print(f"a={a_val} b={b_val} cin={cin_val} | sum={s} cout={c1}")

    print("\n All tests passed! The two carry-out implementations are functionally equivalent. \n \
The factored implementation and the sum-of-products implementation are structurally not identical, but they are functionally equivalent. \n \
This demonstrates that different AIG structures can represent the same Boolean function. \n \
This is a key concept in logic synthesis and optimization, where we aim to find more efficient representations of the same logic. \n \
We need other tchniques to prove functional equivalence, such as SAT solvers or BDDs, since structural hashing alone cannot guarantee functional equivalence.\n")