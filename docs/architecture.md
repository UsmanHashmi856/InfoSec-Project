# Architecture, data-flow diagram, and protocol sequence

## A. Existing centralized classroom simulation
The original Streamlit application and the FastAPI demo endpoint each receive all three plaintext salaries in one process. They are useful for showing the cryptographic operations but do not represent independent founders.

```mermaid
flowchart TD
    F1[Founder 1 salary] --> UI[Streamlit form]
    F2[Founder 2 salary] --> UI
    F3[Founder 3 salary] --> UI
    UI --> ORCH[Single Python process]
    ORCH --> SHAMIR[Shamir share generation]
    SHAMIR --> ENC[AES-GCM encrypted peer shares]
    ENC --> AGG[Aggregate shares by coordinate]
    AGG --> REC[Reconstruct total]
    REC --> RESULT[Display total and average]
```

## B. Independent participant architecture
The distributed demonstration runs three separate FastAPI processes. Each node receives one founder's plaintext salary, creates Shamir shares locally, retains its own coordinate share, and sends the other shares to peers encrypted with pairwise AES-GCM keys. No node receives the other founders' plaintext salaries.

```mermaid
flowchart LR
    subgraph P1[Participant 1 process]
      I1[Salary 1] --> S1[Shamir split]
    end
    subgraph P2[Participant 2 process]
      I2[Salary 2] --> S2[Shamir split]
    end
    subgraph P3[Participant 3 process]
      I3[Salary 3] --> S3[Shamir split]
    end
    S1 <-->|Pairwise AES-GCM shares| S2
    S1 <-->|Pairwise AES-GCM shares| S3
    S2 <-->|Pairwise AES-GCM shares| S3
    S1 --> A1[Aggregate share x=1]
    S2 --> A2[Aggregate share x=2]
    S3 --> A3[Aggregate share x=3]
    A1 --> R[Coordinator reconstructs sum]
    A2 --> R
    A3 --> R
    R --> AVG[Calculate average]
```

## C. Data-flow diagram
```mermaid
flowchart TD
    SAL[One founder's plaintext salary] --> POLY[Generate random degree-2 polynomial]
    POLY --> SHARES[Evaluate at x=1,2,3]
    SHARES --> LOCAL[Keep share for own participant coordinate]
    SHARES --> PACK[Encrypt peer shares with pairwise AES-GCM key]
    PACK --> NET[Send over participant HTTP endpoints]
    NET --> VERIFY[Authenticate tag and session/routing metadata]
    VERIFY --> STORE[Store received share at receiver]
    LOCAL --> STORE
    STORE --> READY{All three founder shares received?}
    READY -->|No| WAIT[Wait for remaining participant]
    WAIT --> READY
    READY -->|Yes| SUM[Add y values at same x coordinate]
    SUM --> AGGSHARE[One aggregate Shamir share]
    AGGSHARE --> COORD[Collect three aggregate shares]
    COORD --> LAGRANGE[Lagrange interpolation at x=0]
    LAGRANGE --> TOTAL[Combined salary only]
    TOTAL --> AVERAGE[Divide by three]
```

## D. Distributed protocol sequence
```mermaid
sequenceDiagram
    participant F1 as Founder 1
    participant N1 as Node 1
    participant F2 as Founder 2
    participant N2 as Node 2
    participant F3 as Founder 3
    participant N3 as Node 3
    participant C as Result coordinator
    F1->>N1: Submit salary 1
    N1->>N1: Generate Shamir shares locally
    N1->>N2: AES-GCM encrypted share for x=2
    N1->>N3: AES-GCM encrypted share for x=3
    F2->>N2: Submit salary 2
    N2->>N2: Generate Shamir shares locally
    N2->>N1: AES-GCM encrypted share for x=1
    N2->>N3: AES-GCM encrypted share for x=3
    F3->>N3: Submit salary 3
    N3->>N3: Generate Shamir shares locally
    N3->>N1: AES-GCM encrypted share for x=1
    N3->>N2: AES-GCM encrypted share for x=2
    N1->>N1: Add received y values at x=1
    N2->>N2: Add received y values at x=2
    N3->>N3: Add received y values at x=3
    C->>N1: Request aggregate share
    N1-->>C: Aggregate share x=1
    C->>N2: Request aggregate share
    N2-->>C: Aggregate share x=2
    C->>N3: Request aggregate share
    N3-->>C: Aggregate share x=3
    C->>C: Reconstruct combined sum
    C-->>F1: Aggregate total and average
```

## E. Mathematical reason secure summation works
Let each founder's secret be the constant term of a random degree-two polynomial over the prime field. For founder i, let f_i(x) be that polynomial and s_i=f_i(0) the salary. At coordinate x, each participant receives f_i(x). The participant adds the three values:

`g(x) = f_1(x) + f_2(x) + f_3(x) (mod p)`

The sum g(x) is itself a degree-two polynomial, and:

`g(0) = f_1(0) + f_2(0) + f_3(0) = s_1+s_2+s_3 (mod p)`

Therefore the three aggregate shares reconstruct the combined salary without reconstructing the individual salary polynomials.

## F. Trust boundaries and limitations
- The participant HTTP endpoints are network boundaries. AES-GCM authenticates share payloads and the session/sender/receiver context.
- Pairwise keys are provisioned manually as environment variables. The setup guide requires the same key for each pair at both endpoints.
- Local demonstration uses HTTP on loopback. Remote deployment requires HTTPS/TLS and network access controls.
- Session data is in memory and is lost on restart.
- The threshold is 3-of-3, so all participants must be online.
- This is not malicious-secure MPC: verifiable secret sharing, zero-knowledge proofs, and Byzantine fault tolerance are not implemented.
- The coordinator can reconstruct the aggregate sum but does not need the original individual salaries in the distributed path.
