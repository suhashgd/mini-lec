class AIG:
    def __init__(self):
        # Node 0 is reserved for constant FALSE (0); -0 isn't distinct in int,
        # so we use 1 for constant TRUE (1) and -1 for constant FALSE (0).
        self.CONST_TRUE = 1
        self.CONST_FALSE = -1

        self.next_id = 2
        self.inputs = {}          # name -> literal (positive int)
        self.gates = {}           # node_id -> (left_lit, right_lit)
        self.strash = {}          # (min_lit, max_lit) -> node_id

    def add_input(self, name: str) -> int:
        if name not in self.inputs:
            self.inputs[name] = self.next_id
            self.next_id += 1
        return self.inputs[name]

    def NOT(self, lit: int) -> int:
        return -lit

    def AND(self, a: int, b: int) -> int:
        # 1. Constant propagation & trivial simplifications
        if a == self.CONST_FALSE or b == self.CONST_FALSE:
            return self.CONST_FALSE
        if a == self.CONST_TRUE:
            return b
        if b == self.CONST_TRUE:
            return a
        if a == b:
            return a
        if a == -b:
            return self.CONST_FALSE

        # 2. Canonicalize operand order for structural hashing
        left, right = (a, b) if abs(a) < abs(b) or (abs(a) == abs(b) and a < b) else (b, a)
        key = (left, right)

        # 3. Return existing node if already strashed
        if key in self.strash:
            return self.strash[key]

        # 4. Allocate new AND gate
        node_id = self.next_id
        self.next_id += 1
        self.gates[node_id] = key
        self.strash[key] = node_id
        return node_id

    def OR(self, a: int, b: int) -> int:
        # De Morgan's Law: A | B = ~(~A & ~B)
        return self.NOT(self.AND(self.NOT(a), self.NOT(b)))

    def XOR(self, a: int, b: int) -> int:
        # A ^ B = (A & ~B) | (~A & B)
        return self.OR(self.AND(a, self.NOT(b)), self.AND(self.NOT(a), b))


if __name__ == "__main__":
    aig = AIG()
    a = aig.add_input("a")
    b = aig.add_input("b")

    # Build (a | b) two different ways to test structural hashing
    out1 = aig.OR(a, b)
    out2 = aig.NOT(aig.AND(aig.NOT(a), aig.NOT(b)))

    print(f"out1 literal: {out1}, out2 literal: {out2}")
    print(f"Structurally identical? {out1 == out2}")
    print(f"Total AND gates allocated: {len(aig.gates)}")
