# Key lifecycle

## Generation
Each protocol run generates fresh P-256 ECDH and ECDSA key pairs using PyCryptodome ECC. A random 16-byte session identifier is created. Pairwise ECDH output is passed through HKDF-SHA256 to derive a 32-byte AES key.

## Distribution
The demo exchanges public ECDH keys and signatures in memory. A real deployment must enroll and verify public signing keys through an authenticated out-of-band mechanism. Never trust a key merely because it arrived in an API request.

## Use
AES-256-GCM encrypts each share packet. Sender ID, receiver ID, and session ID are authenticated as additional authenticated data. PyCryptodome generates a fresh GCM nonce for each encryption.

## Storage
Private keys currently exist only in process memory and are discarded after the run. They are not persisted. Production should use a managed secret store or HSM, access controls, rotation policies, and encrypted backups when needed.

## Rotation and revocation
Fresh keys each run provide run-level rotation. There is no persistent identity registry or revocation service. Production requires key expiry, participant removal, signing-key revocation, compromise response, and session termination.

## Destruction
In-memory key objects become eligible for garbage collection after the run. Python does not guarantee secure memory zeroization. High-assurance deployments need a reviewed cryptographic runtime and key-management system.
