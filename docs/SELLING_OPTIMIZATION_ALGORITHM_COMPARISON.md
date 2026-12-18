# Selling planner algorithms

The production search enumerates whole-lot assignments. It maximizes estimated net proceeds, then retains more stock when net proceeds tie. Stable iteration chooses among remaining ties. Each candidate consumes stock, raw shared storage stock and delivered market, trip and daily transport capacity. Cash at the deadline is a separate constraint.

The search prunes a branch when the sum of the remaining per-route maxima cannot close its cash or net gap. A second optimistic net bound limits the remaining lots to the best attainable average proceeds per lot among the remaining routes. Cross multiplication keeps this comparison exact. Both bounds ignore some shared constraints in the favorable direction, so they can discard only branches that cannot improve the selected result. Before display, the solver reconstructs the allocation in Decimal, verifies the monetary totals and checks every applicable constraint.

| Method | Use |
|---|---|
| Cartesian exhaustive enumeration | Independent mathematical reference on small synthetic cases. |
| Bounded Decimal enumeration | Runs in the API and covers fixed charges, storage loss, per-component rounding and cash. |
| Continuous linear programming | Useful for divisible linear flows. Fractional lots and fixed trip activations require a discrete model here. |
| SciPy MILP | Research reference for cases with exact integer-paisa coefficients. Whole lot counts and binary trip activations are linked by upper and lower bounds. HiGHS uses floating-point arithmetic internally, so the evaluation checks integrality and reevaluates the returned solution with independent Decimal arithmetic. |
| OR-Tools CP-SAT | An integer alternative if future requirements exceed this grid. Adopting it would require explicit coefficient bounds and encoding of fee rounding, plus a demonstrated workload benefit. |

The API reports an optimum after it has completed the bounded search. A timeout may return a verified feasible allocation without any optimality claim. An infeasible result means the completed search found no allocation on that grid. [SciPy MILP reference](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html) · [Independent evaluation](SELLING_OPTIMIZATION_EVALUATION_REPORT.md)
