"""Reproduce the cantilever, rotated cantilever and free-member checks."""
import json
import math

import numpy as np
from scipy import sparse
import fem2d
from benchmarks import A, E, I, L, P, chain, model

TOL = 1e-9


def member(angle, count, supported):
    c, s = math.cos(angle), math.sin(angle)
    points, elements = chain(count)
    nodes = [(c*x, s*x) for x, _ in points]
    clamp = [{"node": 0, "dofs": ["u", "v", "phi"]}] if supported else []
    return fem2d.Model(model(nodes, elements, clamp, nodal=[{"node": count, "Fy": -P}]))


def cantilever(degrees, count):
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    m = member(angle, count, True)
    r = fem2d.solve_case(m, {"LC1": 1})
    tip = r["u"][-3:]
    axial = -P*s*L/(E*A)
    transverse = -P*c*L**3/(3*E*I)
    rotation = -P*c*L**2/(2*E*I)
    target = [c*axial-s*transverse, s*axial+c*transverse, rotation]
    np.testing.assert_allclose(tip, target, rtol=TOL, atol=1e-10)
    np.testing.assert_allclose(r["R"][:3], [0, P, P*L*c], rtol=TOL, atol=1e-7)
    balance = fem2d.equilibrium(m, r)
    if max(*balance.values(), r["residual"]) > TOL:
        raise AssertionError("unbalanced model")
    return dict(angle_deg=degrees, elements=count, tip_global=tip.tolist(),
                target=target, reaction=r["R"][:3].tolist(), kappa2=1/r["rcond"],
                residual=r["residual"], **balance)


def free_member():
    m = member(math.pi/6, 1, False)
    f, loads = fem2d.case_loads(m, {"LC1": 1})
    K, _ = fem2d.assemble(m, loads, f)
    if not sparse.isspmatrix_csr(K):
        raise AssertionError("expected CSR assembly")
    d = np.sqrt(K.diagonal())
    H = (sparse.diags(1/d) @ K @ sparse.diags(1/d)).toarray()
    eigenvalues = np.linalg.eigvalsh(H)
    nullity = int(sum(abs(eigenvalues) < 1e-12*eigenvalues[-1]))
    modes = np.zeros((m.N, 3))
    modes[0::3, 0] = modes[1::3, 1] = modes[2::3, 2] = 1
    modes[0::3, 2], modes[1::3, 2] = -m.X[:, 1], m.X[:, 0]
    basis = d[:, None]*modes
    defects = np.linalg.norm(H@basis, axis=0)/(eigenvalues[-1]*np.linalg.norm(basis, axis=0))
    if nullity != 3 or max(defects) > 1e-12:
        raise AssertionError("unexpected rigid modes")
    # Virtual work of unbalanced tip load against each rigid motion = force/moment balance.
    resultant = modes.T @ f
    np.testing.assert_allclose(resultant, [0, -P, -P*L*math.cos(math.pi/6)])
    try:
        fem2d.solve_case(m, {"LC1": 1})
    except fem2d.MechanismError as exc:
        return dict(nullity=nullity, rank=m.N-nullity, scaled_eigenvalues=eigenvalues.tolist(),
                    mode_defects=defects.tolist(), applied_resultant=resultant.tolist(),
                    solver=str(exc), condition="infinite")
    raise AssertionError("free member accepted")


if __name__ == "__main__":
    print(json.dumps({"cantilevers": [cantilever(0, 1), cantilever(30, 2)],
                      "free": free_member()}, indent=2, allow_nan=False))
