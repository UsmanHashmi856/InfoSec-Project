# Secure Salary Average using MPC

A coursework prototype for three-party salary aggregation using Shamir Secret Sharing, ECDH, ECDSA, HKDF, and AES-GCM.

## Quick start: Streamlit local demonstration

    python -m venv .venv
    # Windows: .venv\\Scripts\\activate
    # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    streamlit run app.py

The existing Streamlit form is a centralized classroom simulation: one process receives all three salary inputs. Do not use it for real confidential salary data.

## REST API

    uvicorn api:app --reload

- Health: GET /health
- Protocol information: GET /v1/info
- Classroom aggregate demo: POST /v1/demo/aggregate
- Interactive docs: http://localhost:8000/docs

The API demo also receives all three salaries centrally. It demonstrates REST integration, not independent participant privacy.

## Three independent participant processes

A separate participant service is included. Each node accepts only its owner's salary, creates Shamir shares locally, and sends encrypted shares to the other nodes. See [the complete setup guide](docs/distributed_setup.md).

Quick outline:
1. Generate three distinct 32-byte pairwise keys and configure the matching key on both nodes in each pair.
2. Start three instances of `distributed_node:app` with participant IDs 1, 2, and 3, separate ports, peer URLs, and their pairwise keys.
3. Submit each salary separately using `distributed_client.py` and one fresh shared session ID.
4. Call `/v1/distributed/result/{session_id}` on any participant node to reconstruct the aggregate.

The distributed setup guide includes exact commands, environment variables, endpoint details, and an expected example. This is a teaching implementation with pre-shared keys, in-memory state, and no built-in TLS or identity authority. Use localhost for the coursework demo; do not use real salary data without security review.

## Security demonstrations

    python attacks/demo_attacks.py

Demonstrates AES-GCM ciphertext tampering detection, rejection of cross-session replay, and field-range validation.

## Benchmark

    python benchmark.py --iterations 25

Reports min, mean, median, p95, and max local end-to-end latency for the single-process protocol. It is not a network or distributed scaling benchmark.

## Tests

    pytest -q

GitHub Actions runs the test suite on pushes and pull requests.

## Documentation
- [Threat model](docs/threat_model.md)
- [Key lifecycle](docs/key_lifecycle.md)
- [Architecture and data flow](docs/architecture.md)
- [Distributed participant setup](docs/distributed_setup.md)
- [Security evaluation](docs/security_evaluation.md)
- [Course presentation and viva preparation](docs/course_presentation.md)

## Limitations
- The original Streamlit and `/v1/demo/aggregate` paths are centralized demos.
- The separate participant node path runs three independent processes, but uses manually provisioned pairwise shared keys.
- Session shares are held in memory and are lost on restart.
- The threshold is 3-of-3; all participants must be online.
- No external identity authority, persistent replay database, TLS termination, verifiable secret sharing, malicious-secure MPC, or Byzantine fault tolerance is included.
- The attack demonstrations are focused functional tests, not a full penetration test.
- No formal side-channel assessment has been performed.

Do not use this educational prototype for production salary data without independent security review and a production-grade distributed protocol.
