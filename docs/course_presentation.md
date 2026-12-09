# Course presentation and viva preparation

## 60-second project explanation
Our project demonstrates secure salary aggregation for three founders. Each founder's salary is split into three Shamir shares over a finite field. In the distributed demonstration, each founder runs a separate participant process and sends the other participants only AES-GCM-protected shares using pairwise pre-provisioned keys. Each participant adds the shares it receives at the same Shamir coordinate. The three resulting aggregate shares are sufficient to reconstruct the combined salary, and the average is calculated from that sum. The coordinator reconstructs the aggregate rather than each individual salary.

## Explain the cryptographic components
- Shamir Secret Sharing: represents a secret as evaluations of a random polynomial over a finite field. The secret is the constant term.
- Secure summation: addition of shares at matching coordinates produces valid shares of the sum because polynomial evaluation and addition are linear.
- AES-GCM: encrypts each share in transit and authenticates its ciphertext and routing/session metadata.
- Pairwise keys: this coursework implementation provisions a distinct 256-bit key for each participant pair outside the application.
- Threshold: this implementation uses three shares and requires all three for reconstruction (3-of-3).

## Likely viva questions

### Does the server see the salaries?
In the independent-process demonstration, each participant node receives only its owner's salary. Peers receive encrypted Shamir shares. The result coordinator receives aggregate shares, not the original salary values. The original Streamlit local demo and `/v1/demo/aggregate` endpoint are centralized demonstrations and do receive all three inputs in one process.

### Why Shamir Secret Sharing?
It splits a value into mathematically related shares. Fewer than the threshold number of shares do not reveal the secret under the scheme's information-theoretic model, assuming correct randomness and field arithmetic.

### Why AES-GCM?
It provides authenticated encryption, so a modified ciphertext or authenticated metadata is rejected during decryption.

### What happens if a participant goes offline?
The current threshold is 3-of-3, so the calculation cannot complete without all three participants. A 2-of-3 design would improve availability but change the privacy threshold and protocol design.

### Is the system malicious-secure?
No. It is an educational semi-honest-style demonstration. It does not implement verifiable secret sharing, zero-knowledge proofs, Byzantine fault tolerance, or robust malicious-participant detection.

### How are keys managed?
Pairwise AES keys are generated and provisioned out-of-band as environment variables. They must be kept out of Git and logs. This is a teaching setup, not a complete enterprise key-management lifecycle.

### What attacks are demonstrated?
Ciphertext tampering, cross-session replay, and out-of-field input rejection. These show specific controls, not a comprehensive penetration test.

### What does the benchmark measure?
The benchmark measures local end-to-end protocol execution time for the original single-process simulation. It is not a network latency or distributed scaling benchmark.

## Demonstration checklist
1. Start three participant processes on ports 8001, 8002, and 8003.
2. Show their `/health` endpoints and distinct participant IDs.
3. Generate three pairwise keys and set matching values on both nodes in each pair.
4. Submit one salary separately to each participant using the same fresh session ID.
5. Explain that network payloads contain encrypted shares rather than plaintext salaries.
6. Call the result endpoint and verify the sum and average against the expected arithmetic.
7. Run the attack demonstrations and automated tests.
8. Explain limitations honestly: 3-of-3 availability, shared-key provisioning, in-memory state, no TLS included in local mode, and no malicious security.

## Academic integrity
Use this guide to understand and explain the implementation in your own words. Be prepared to walk through the code and run the demo live; do not claim features or guarantees that are not implemented.
