# Security evaluation and demonstrations

Run python attacks/demo_attacks.py to demonstrate:

| Demonstration | Expected result | Defense |
|---|---|---|
| Modify encrypted share ciphertext | Decryption rejected | AES-GCM authentication tag |
| Replay packet into a different session | Decryption rejected | Session binding and authenticated data |
| Submit salary outside the field | Input rejected | Field range validation |

These are functional demonstrations, not penetration tests or proof of security. They do not demonstrate timing leakage or brute-force resistance. Timing measurements are noisy and are not a security guarantee.

Run python benchmark.py --iterations 25. It measures end-to-end local protocol latency including key generation, key exchange, share encryption/decryption, aggregation, and reconstruction. It does not measure network latency or independent participant scaling.

Trade-offs: three-of-three reconstruction requires all participants online; authenticated encryption adds integrity protection and computational overhead; local simulation is easy to demonstrate but centralizes inputs.
