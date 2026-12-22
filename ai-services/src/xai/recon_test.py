from adapters.bundle_adapter import BundleModelAdapter
from algorithms.stream_attribution import build_reconciliation_inputs
from algorithms.cross_level_reconciliation import reconcile_streams

a = BundleModelAdapter()
phi, u, S, total = build_reconciliation_inputs(a, {})
res = reconcile_streams(phi, u, S)
print(sum(float(r["r_i"].sum()) for r in res.values()), total)

for s, r in res.items():
    d = r["diagnostics"]
    print(s, {k: d.get(k) for k in ("near_zero", "capped", "sign_mismatch", "unallocated")})