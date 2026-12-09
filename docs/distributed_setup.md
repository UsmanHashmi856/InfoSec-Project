# Three independent participant processes

This is a teaching deployment showing separate participant processes. Each process accepts only its owner's salary, creates a Shamir polynomial locally, and sends the other participants their shares encrypted with pairwise AES-GCM keys. A node stores one share from each founder and exposes its aggregate share only after all three submissions arrive. The result endpoint reconstructs the combined total from the three aggregate shares.

## Important security scope
This implementation is a meaningful step beyond the single-process simulation, but it is not production-grade MPC. Pairwise keys are manually provisioned shared secrets; there is no automated identity authority, persistent storage, TLS configuration, durable replay database, denial-of-service protection, or malicious-secure/verifiable secret sharing. Use localhost for the classroom demo. For remote use, put every node behind HTTPS and authenticated network access. Never deploy this with real salary data without review.

## 1. Generate pairwise keys
Generate three independent 32-byte keys and configure the same key on both endpoints of each pair:

    python -c "import secrets; print(secrets.token_hex(32))"

- Participant 1 and 2: `MPC_PAIR_KEY_1_2`
- Participant 1 and 3: `MPC_PAIR_KEY_1_3`
- Participant 2 and 3: `MPC_PAIR_KEY_2_3`

Each node needs both pairwise keys involving its own ID. Never commit these values to Git.

## 2. Configure three local terminals
Install dependencies once:

    pip install -r requirements.txt

Set the following environment variables in each terminal. Use the same pair key values for the corresponding pair on both nodes.

Participant 1 (port 8001):

    MPC_PARTICIPANT_ID=1
    MPC_PEER_URLS={"2":"http://127.0.0.1:8002","3":"http://127.0.0.1:8003"}
    MPC_PAIR_KEY_1_2=<shared-hex-key-12>
    MPC_PAIR_KEY_1_3=<shared-hex-key-13>
    uvicorn distributed_node:app --port 8001

Participant 2 (port 8002):

    MPC_PARTICIPANT_ID=2
    MPC_PEER_URLS={"1":"http://127.0.0.1:8001","3":"http://127.0.0.1:8003"}
    MPC_PAIR_KEY_1_2=<same-shared-hex-key-12>
    MPC_PAIR_KEY_2_3=<shared-hex-key-23>
    uvicorn distributed_node:app --port 8002

Participant 3 (port 8003):

    MPC_PARTICIPANT_ID=3
    MPC_PEER_URLS={"1":"http://127.0.0.1:8001","2":"http://127.0.0.1:8002"}
    MPC_PAIR_KEY_1_3=<same-shared-hex-key-13>
    MPC_PAIR_KEY_2_3=<same-shared-hex-key-23>
    uvicorn distributed_node:app --port 8003

On Windows PowerShell, set variables with `$env:NAME='value'`. On macOS/Linux, use `export NAME='value'`. Run each Uvicorn command in its own terminal.

## 3. Submit each founder's own salary
Use the same new session ID for all three submissions. Do not reuse a session ID.

    python distributed_client.py --participant 1 --url http://127.0.0.1:8001 --session salary_demo_2026_11_28 --salary 85000
    python distributed_client.py --participant 2 --url http://127.0.0.1:8002 --session salary_demo_2026_11_28 --salary 92000
    python distributed_client.py --participant 3 --url http://127.0.0.1:8003 --session salary_demo_2026_11_28 --salary 105000

Then ask any node to calculate the aggregate (for example participant 1):

    curl http://127.0.0.1:8001/v1/distributed/result/salary_demo_2026_11_28

Expected total: 282000. Expected average: 94000.0. The result endpoint returns only the aggregate.

## API endpoints
- `POST /v1/participant/submit`: local owner submits salary to their own node.
- `POST /v1/participant/receive-share`: accepts a pairwise authenticated encrypted share from a peer.
- `GET /v1/participant/aggregate-share/{session_id}`: returns this node's aggregated share once all inputs arrive.
- `GET /v1/distributed/result/{session_id}`: collects aggregate shares and reconstructs the sum.
- `GET /health`: node health.

## Limitations
Sessions are in-memory and expire after a configurable TTL. Restarting a node loses session state. The result endpoint is not authenticated, so only run on a trusted local network in this coursework demonstration. Pairwise keys authenticate possession of a shared secret but do not provide non-repudiation. A malicious participant can submit inconsistent data or disrupt the session. This protocol is semi-honest at best, not malicious-secure.
