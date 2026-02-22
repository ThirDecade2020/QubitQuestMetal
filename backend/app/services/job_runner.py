from typing import Dict, Any

from qiskit_ibm_runtime import Sampler

from .circuit_builder import build_bell_pair
from .ibm_client import get_service, get_backend
from .transpile_service import transpile_for_backend
from .metrics import count_gates

SHOTS = 256


def _extract_counts_from_sampler_v2_result(result: Any) -> Dict[str, int]:
    pub_res = result[0]
    data = pub_res.data  # DataBin

    if hasattr(data, "meas"):
        meas_obj = getattr(data, "meas")
    elif hasattr(data, "c"):
        meas_obj = getattr(data, "c")
    else:
        keys = list(data.keys())
        if not keys:
            return {}
        meas_obj = getattr(data, keys[0])

    if hasattr(meas_obj, "get_counts"):
        return meas_obj.get_counts()

    if hasattr(meas_obj, "get_int_counts"):
        int_counts = meas_obj.get_int_counts()
        num_bits = getattr(meas_obj, "num_bits", None)
        if num_bits is None:
            return {str(k): int(v) for k, v in int_counts.items()}
        return {format(int(k), f"0{num_bits}b"): int(v) for k, v in int_counts.items()}

    raise AttributeError("Could not extract counts from SamplerV2 result DataBin.")


def _estimate_cost_usd(*, shots_requested: int, transpiled_total_gates: int) -> Dict[str, Any]:
    """
    MVP cost estimate placeholder.

    IBM Quantum access is not priced per-gate in a simple public way on free-tier.
    For now we return a stable structure with a placeholder estimate of $0.00.

    Later, this can be replaced with:
      - real provider pricing (per-shot / per-second / per-task)
      - user plan detection
      - cloud marketplace billing integration
    """
    return {
        "currency": "USD",
        "estimated_cost": 0.0,
        "model": "placeholder_free_tier",
        "inputs": {
            "shots_requested": shots_requested,
            "transpiled_total_gates": transpiled_total_gates,
        },
        "notes": "Provider pricing is not per-gate; MVP returns placeholder $0.00.",
    }


def run_bell_job(ibm_token: str) -> Dict:
    """
    Submit a Bell circuit to IBM hardware using SamplerV2 and return:
      - counts/probs
      - Bell proxy fidelity: F = P(00) + P(11)
      - logical + transpiled gate counts
      - cost estimate placeholder
    """
    service = get_service(ibm_token)
    backend = get_backend(service)

    logical_qc = build_bell_pair()
    logical_counts = count_gates(logical_qc)

    transpiled_qc = transpile_for_backend(logical_qc, backend)
    transpiled_counts = count_gates(transpiled_qc)

    sampler = Sampler(mode=backend)
    job = sampler.run([transpiled_qc], shots=SHOTS)
    result = job.result()

    counts = _extract_counts_from_sampler_v2_result(result)

    total_shots = int(sum(counts.values())) if counts else 0
    probs = {k: (v / total_shots) for k, v in counts.items()} if total_shots else {}

    bell_fidelity = float(probs.get("00", 0.0) + probs.get("11", 0.0))

    cost = _estimate_cost_usd(
        shots_requested=SHOTS,
        transpiled_total_gates=transpiled_counts.total_gates,
    )

    return {
        "backend": backend.name,
        "shots_requested": SHOTS,
        "shots_returned": total_shots,
        "counts": counts,
        "probs": probs,
        "bell_fidelity": bell_fidelity,
        "logical_gate_counts": {
            "total_gates": logical_counts.total_gates,
            "two_qubit_gates": logical_counts.two_qubit_gates,
        },
        "transpiled_gate_counts": {
            "total_gates": transpiled_counts.total_gates,
            "two_qubit_gates": transpiled_counts.two_qubit_gates,
        },
        "transpiled_total_instructions": len(transpiled_qc.data),
        "databin_fields": list(result[0].data.keys()),
        "cost_estimate": cost,
    }
