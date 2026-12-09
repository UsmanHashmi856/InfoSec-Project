# Threat model

## Assets
Private salary inputs, Shamir shares, session identifiers, ECDH private keys, ECDSA signing keys, and aggregate output.

## Trust boundaries
- Streamlit browser session to Python application.
- API client to FastAPI process.
- Encrypted participant share exchange in the protocol simulation.
- Runtime and cloud hosting environment.

## Adversaries
- Honest-but-curious participant who follows the protocol but attempts to infer another salary.
- Network attacker who observes, modifies, reorders, or replays packets.
- Invalid client submitting malformed values or duplicate shares.
- Malicious participant submitting fabricated data. The implementation has no verifiable secret sharing or Byzantine fault tolerance.

## Guarantees and limits
- Shamir shares use PyCryptodome cryptographically secure randomness.
- AES-GCM provides confidentiality and integrity for encrypted share packets.
- ECDH plus HKDF derives pairwise session keys; ECDSA verifies exchange-key signatures within the local demo.
- The polynomial degree is two for three participants, so reconstruction is 3-of-3. It cannot tolerate one participant being offline.
- Streamlit and the demo API process all three plaintext salaries in one process. They do not provide independent-founder privacy. Do not submit real confidential salary data to the public demo endpoint.
- Signing keys are generated in the same process. There is no external identity authority or pinned signing-key registry, so real-world identity is not authenticated.
- No malicious-secure MPC proof, formal side-channel analysis, traffic-analysis protection, or production security review is claimed.

## Mitigations
Use HTTPS/TLS, keep secrets out of source control and logs, enroll public signing keys out-of-band, generate fresh session IDs and ephemeral keys, apply authentication and request limits, and avoid logging request bodies. Production requires independently operated participant services, verifiable secret sharing, persistent replay protection, identity enrollment, and security review.

## Residual risks
Three-of-three requires all participants online. A malicious participant can disrupt availability. The demo API centralizes inputs. Public deployment without authentication and rate limiting can be abused.
