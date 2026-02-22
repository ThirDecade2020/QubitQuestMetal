from fastapi import APIRouter, HTTPException, Header
from qiskit.qasm2 import dumps

from ..services.circuit_builder import build_bell_pair
from ..services.metrics import count_gates
from ..services.ibm_client import get_service, get_backend, IBM_INFO
from ..services.job_runner import run_bell_job

router = APIRouter(prefix="/bell", tags=["bell"])


@router.get("/circuit")
def get_bell_circuit_qasm():
    qc = build_bell_pair()
    return {"qasm": dumps(qc)}


@router.get("/metrics")
def get_bell_metrics():
    qc = build_bell_pair()
    counts = count_gates(qc)

    return {
        "algorithm": "bell_pair",
        "shots": 256,
        "logical_total_gates": counts.total_gates,
        "logical_two_qubit_gates": counts.two_qubit_gates,
    }


@router.get("/ibm-info")
def get_ibm_backend_info(x_ibm_token: str = Header(..., description="IBM Quantum API token")):
    """
    Verifies connectivity to IBM and returns backend metadata.
    Header name: X-IBM-Token
    """
    try:
        service = get_service(x_ibm_token.strip())
        backend = get_backend(service)
        status = backend.status()

        return {
            "company": IBM_INFO.company,
            "qubit_type": IBM_INFO.qubit_type,
            "backend_name": backend.name,
            "num_qubits": getattr(backend, "num_qubits", None),
            "operational": getattr(status, "operational", None),
            "pending_jobs": getattr(status, "pending_jobs", None),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/run")
def run_bell_on_hardware(x_ibm_token: str = Header(..., description="IBM Quantum API token")):
    """
    Submits the Bell circuit to real IBM hardware and returns results.
    Header name: X-IBM-Token
    """
    try:
        return run_bell_job(x_ibm_token.strip())
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
