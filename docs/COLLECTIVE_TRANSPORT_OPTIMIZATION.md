# Bounded transport model

For each vehicle and trip choose a binary use flag and nonnegative kilograms by participant. Deliver each lot exactly once in aggregate, respect trip capacity and stay within each vehicle's trip limit. All deliveries use the earliest common date. Participants must specify a matching destination. Trip limits represent assumed feasible same-day runs.

Minimize trips times fixed, loading and unloading charges plus the total kilograms times a variable rate and all personal pickup and handling costs. Nonnegative costs and identical vehicles make the ceiling of total kg divided by capacity a lower bound attained by filling trips in input order and rotating vehicles. This proves minimum cost for divisible lots including ties at zero fixed charge. The service independently checks cargo conservation, load limits, trip limits and each allocation total.

The input permits 2–20 participants, 1–20 identical vehicles and 1–10 trips per vehicle. Kg and quintal inputs allow six decimal places. For mixed fleets or indivisible bins a future mixed integer formulation would need explicit vehicle types and assignment constraints. This schema rejects extra fields. No LP solver is needed here.

Outcomes include optimal, infeasible, missing information and a 250 ms load-construction timeout. A feasible-only status is reserved for future bounded search. Invalid inputs return validation errors. No partial plan is returned after timeout.

