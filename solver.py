from pysat.formula import CNF
from pysat.solvers import Glucose3


def aig_to_cnf(aig, target_lit: int):
    """
    Converts an AIG instance and a target literal into a PySAT CNF formula.

    Returns:
        cnf: pysat.formula.CNF
        input_var_map: dict mapping input_name -> dimacs_var_id
    """
    cnf = CNF()
    id_to_var = {}
    next_var = 1

    def get_var(aig_id: int) -> int:
        nonlocal next_var
        if aig_id not in id_to_var:
            id_to_var[aig_id] = next_var
            next_var += 1
        return id_to_var[aig_id]

    # Dedicated variable locked to TRUE so CONST_TRUE (1) and CONST_FALSE (-1)
    # never collide with DIMACS variable 1.
    const_true_var = next_var
    next_var += 1
    cnf.append([const_true_var])

    def to_dimacs_lit(lit: int) -> int:
        if lit == aig.CONST_TRUE:
            return const_true_var
        if lit == aig.CONST_FALSE:
            return -const_true_var
        v = get_var(abs(lit))
        return -v if lit < 0 else v

    # Register primary inputs
    input_var_map = {}
    for name, inp_id in aig.inputs.items():
        input_var_map[name] = get_var(inp_id)

    # Encode every AND gate: g <-> (a AND b)
    for gate_id, (left_lit, right_lit) in aig.gates.items():
        g = get_var(gate_id)
        a = to_dimacs_lit(left_lit)
        b = to_dimacs_lit(right_lit)
        cnf.append([-a, -b, g])
        cnf.append([-g, a])
        cnf.append([-g, b])

    # Assert target_lit must evaluate to TRUE (1)
    cnf.append([to_dimacs_lit(target_lit)])
    return cnf, input_var_map


def check_sat(aig, target_lit: int, solver_cls=Glucose3):
    """
    Checks whether `target_lit` can be 1.
    Returns (is_sat: bool, env: dict[str, int] | None) with 0/1 values
    matching aig.eval_lit(target_lit, env).
    """
    cnf, input_var_map = aig_to_cnf(aig, target_lit)
    with solver_cls(bootstrap_with=cnf.clauses) as solver:
        if not solver.solve():
            return False, None

        model = solver.get_model()
        truth = {abs(lit): (1 if lit > 0 else 0) for lit in model}
        env = {
            name: truth.get(dimacs_var, 0)
            for name, dimacs_var in input_var_map.items()
        }
        return True, env