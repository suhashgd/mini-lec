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
