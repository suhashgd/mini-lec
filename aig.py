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
        """Main primitive for building AIGs. Returns a literal representing the AND of a and b."""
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


    def eval_lit(self, lit: int, env: dict) -> int:
        """Evaluate a literal in the given environment.
        lit is the function to evaluate, and env is a dictionary mapping input names to 0/1 values.
        Non-memoised recursive evaluation is used here for simplicity, but memoization could be added for efficiency.
        """
        if lit == self.CONST_TRUE:
            return 1
        if lit == self.CONST_FALSE:
            return 0

        var = abs(lit)
        is_neg = lit < 0

        # Check primary inputs
        for name, inp_id in self.inputs.items():
            if inp_id == var:
                val = env[name]
                return val ^ 1 if is_neg else val

        # Recursively evaluate AND gate
        left, right = self.gates[var]
        val = self.eval_lit(left, env) & self.eval_lit(right, env)
        return val ^ 1 if is_neg else val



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


    for env in [{"a": 0, "b": 0}, {"a": 0, "b": 1}, {"a": 1, "b": 0}, {"a": 1, "b": 1}]:
        val1 = aig.eval_lit(out1, env)
        val2 = aig.eval_lit(out2, env)
        print(f"env: {env}, out1: {val1}, out2: {val2}, match? {val1 == val2}") 