# Information Security Project
A Secure Multi-Party Computation (MPC) application using Shamir Secret Sharing to calculate the average salary of three participants without revealing their individual salaries.

# Secure Salary Average Using Multi-Party Computation (MPC)

A privacy-preserving salary aggregation application using **Shamir Secret Sharing** and **Secure Multi-Party Computation (MPC)**.

The project demonstrates how three independent participants can calculate their combined salary and average without directly revealing their individual salaries to one another.

The main implementation uses three independent FastAPI participant nodes to perform distributed secure computation. An earlier centralized Streamlit implementation is also included for comparison and educational demonstration.

## Live Application

**Deployed Frontend:** https://secure-salary-mpc-frontend.onrender.com/

The deployed application communicates with three separately configured participant services. Each participant submits their salary to their respective node.

## Project Overview

This project was developed as part of the **CS-3002: Information Security** course.

The objective is to demonstrate how Multi-Party Computation can perform calculations over private inputs belonging to multiple participants.

The project implements Shamir Secret Sharing to divide individual salaries into mathematical shares. These shares are exchanged between participant nodes using encrypted communication.

The distributed implementation aggregates the shares and reconstructs only the combined salary, rather than reconstructing individual salaries.

### Example

Three participants independently submit their salaries:

| Participant | Salary |
| --- | --- |
| Participant 1 | 85,000 |
| Participant 2 | 92,000 |
| Participant 3 | 105,000 |
| **Combined Salary** | **282,000** |
| **Average Salary** | **94,000** |

The final result contains the combined salary and average, not the individual salaries.

## Project Implementations

This repository contains two implementations of the salary aggregation system.

### 1\. Distributed MPC Implementation (Main Project)

The distributed implementation is the primary version of this project and demonstrates the actual multi-party computation workflow.

It uses three independent FastAPI participant nodes running on separate ports or services.

Each participant interacts with their own node rather than submitting their salary to one centralized application.

**How it works:**

1. Three independent participant nodes are started.
2. Each participant submits their salary to their assigned node.
3. Each node generates Shamir Secret Shares locally.
4. The node retains its own share and encrypts the remaining shares.
5. Encrypted shares are exchanged between participant nodes.
6. Each node aggregates the shares it receives.
7. Three aggregate shares are collected.
8. The combined salary is reconstructed using Lagrange interpolation.
9. The average salary is calculated by dividing the combined salary by three.

The distributed implementation uses pairwise pre-shared AES-GCM encryption keys to protect communication between participant nodes.

**Main files:**

- `distributed_node.py` – Implements the independent participant FastAPI service.
- `distributed_client.py` – Submits an individual participant's salary to their assigned node.
- `mpc.py` – Implements Shamir Secret Sharing and mathematical aggregation.
- `frontend/` – Contains the web interface used to interact with the distributed services.

**Deployment:**

The distributed participant services are configured separately, and the frontend communicates with their respective service URLs.

Live application:

https://secure-salary-mpc-frontend.onrender.com/

### 2\. Centralized Streamlit Implementation (Earlier Demonstration)

The repository also includes an earlier Streamlit application developed to demonstrate the basic cryptographic workflow.

Unlike the distributed implementation, this version receives all three participants' salaries through a single application interface running locally.

The application performs the cryptographic operations and displays the combined salary and average.

This implementation is useful for demonstrating the basic concepts of Shamir Secret Sharing and secure summation, but it does not provide independent participant privacy because one application process receives all three original salaries.

**Main files:**

- `app.py` – Streamlit frontend.
- `api.py` – Centralized FastAPI classroom API.
- `protocol.py` – Integrates the centralized cryptographic protocol.
- `mpc.py` – Implements the underlying secret-sharing operations.
- `key_exchange.py` – Implements ECDH key exchange and HKDF-based key derivation.
- `authentication.py` – Implements ECDSA signature operations.
- `secure_channel.py` – Implements AES-GCM encryption and decryption.

**Run locally:**

bash

```bash
streamlit run app.py
```

The application normally becomes available at:

`http://localhost:8501`

**Important distinction:** The Streamlit implementation is a centralized demonstration, whereas the three-node FastAPI implementation is the main distributed MPC system.

## Project Objectives

- Implement Shamir Secret Sharing for three participants.
- Enable independent participant salary submissions.
- Exchange encrypted shares between participant nodes.
- Calculate the combined salary without reconstructing individual salaries.
- Calculate the average salary from the aggregate result.
- Implement secure communication using AES-GCM.
- Demonstrate cryptographic concepts through security testing.
- Develop a responsive web application.
- Integrate REST APIs for communication between participant services.
- Deploy the distributed application for remote access.

## Cryptographic Concepts

### 1\. Shamir Secret Sharing

Shamir Secret Sharing is a cryptographic technique that divides a secret into multiple shares.

This project uses a 3-of-3 threshold scheme based on polynomial interpolation over a finite field.

Each participant's salary is represented as the constant term of a random polynomial:

`f(x) = s + ax + bx² mod p`

Where:

- `s` represents the original salary.
- `a` and `b` are randomly generated coefficients.
- `p` is the prime number used for modular arithmetic.

The polynomial is evaluated at three positions to generate three shares.

All three shares are required to reconstruct the original secret under this scheme.

### 2\. Secure Summation

Instead of reconstructing individual salaries, the distributed implementation aggregates the shares.

Each participant node receives the corresponding shares from the other participants and adds them using modular arithmetic.

The resulting aggregate shares belong to a polynomial representing the sum of all three original salary polynomials.

The combined salary can then be reconstructed from the aggregate shares without reconstructing the individual salary polynomials.

### 3\. AES-256-GCM

AES-GCM is used to encrypt and authenticate the share packets exchanged between distributed participant nodes.

It provides confidentiality and integrity protection for the encrypted share data.

The distributed implementation uses pairwise pre-shared encryption keys configured through environment variables.

### 4\. Additional Cryptographic Modules

The centralized protocol demonstration also includes:

- ECDH using the P-256 elliptic curve.
- ECDSA signatures using P-256.
- HKDF with SHA-256 for key derivation.
- AES-256-GCM authenticated encryption.

These modules belong to the centralized protocol demonstration and should not be confused with the pairwise pre-shared key mechanism used by the distributed nodes.

## System Architecture

The project has two separate execution paths.

### Distributed Architecture

The main distributed architecture consists of three independent participant nodes.

Each node:

- Accepts only its assigned participant's salary.
- Generates Shamir shares locally.
- Retains its own share.
- Encrypts and sends the remaining shares to the other nodes.
- Receives and validates encrypted shares.
- Aggregates the received shares.
- Provides its aggregate share for final reconstruction.

The result endpoint collects the aggregate shares and reconstructs the combined salary.

### Centralized Architecture

The earlier Streamlit application and centralized FastAPI demonstration receive all three salary inputs in a single Python process.

They execute the cryptographic protocol locally.

This architecture is intended for educational demonstration and comparison, not independent participant privacy.

## Technologies Used

| Technology | Purpose |
| --- | --- |
| Python | Main programming language |
| PyCryptodome | Cryptographic operations |
| FastAPI | REST API and distributed participant services |
| Uvicorn | ASGI server |
| Pydantic | Request validation |
| HTTPX | Communication between participant nodes |
| Streamlit | Centralized demonstration interface |
| HTML | Frontend structure |
| CSS | Frontend styling |
| JavaScript | Frontend functionality and API communication |
| Pytest | Automated testing |
| Render | Cloud deployment |
| GitHub Actions | Automated test execution |

## Features

- Three-party secure salary aggregation.
- Shamir Secret Sharing.
- Independent participant processes.
- Encrypted share exchange using AES-256-GCM.
- Distributed aggregation and reconstruction.
- REST API integration.
- Responsive web interface.
- Centralized Streamlit demonstration.
- ECDH and ECDSA modules in the centralized implementation.
- HKDF-based key derivation.
- Input validation and session handling.
- Security attack demonstrations.
- Automated integration and security tests.
- Performance benchmarking.
- Cloud-hosted frontend.

## Getting Started

### Prerequisites

- Python 3.10 or newer.
- pip.
- Git.
- A terminal or command prompt.

### 1\. Clone the Repository

bash

```bash
git clone https://github.com/YOUR_USERNAME/secure-salary-mpc.git
cd secure-salary-mpc
```

### 2\. Create a Virtual Environment

bash

```bash
python -m venv .venv
```

Activate the environment.

**Windows:**

powershell

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

bash

```bash
source .venv/bin/activate
```

### 3\. Install Dependencies

bash

```bash
python -m pip install -r requirements.txt
```

## Running the Distributed Implementation

The distributed implementation requires three independently running FastAPI participant nodes.

Each node represents one participant and runs on a separate port or service.

For a complete configuration guide, refer to:

`docs/distributed_setup.md`

The guide explains:

- Generating pairwise encryption keys.
- Configuring participant IDs.
- Setting peer service URLs.
- Starting the three participant nodes.
- Submitting salaries independently.
- Retrieving the combined salary and average.

For a local demonstration, the three nodes can run on ports 8001, 8002, and 8003.

Example:

bash

```bash
uvicorn distributed_node:app --port 8001
```

bash

```bash
uvicorn distributed_node:app --port 8002
```

bash

```bash
uvicorn distributed_node:app --port 8003
```

Each participant submits their salary through `distributed_client.py` using their assigned participant ID and node URL.

Use the same session ID for all three participants.

Refer to the distributed setup documentation for the exact commands and environment variables.

**Security note:** Never commit encryption keys or confidential information to the repository.

## Running the Centralized Streamlit Demonstration

To run the earlier centralized application:

bash

```bash
streamlit run app.py
```

Open:

`http://localhost:8501`

This interface receives all three salaries in one application process and performs the calculation locally.

It is included as an educational demonstration of the original implementation.

## Running the Centralized FastAPI Demonstration

The original centralized FastAPI application can be started with:

bash

```bash
uvicorn api:app --reload
```

Open the interactive API documentation:

`http://localhost:8000/docs`

Available endpoints:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Health check |
| GET | `/v1/info` | Protocol information |
| POST | `/v1/demo/aggregate` | Centralized aggregation demonstration |

This API is separate from the distributed participant services.

## Security Demonstrations

Run the security demonstrations:

bash

```bash
python attacks/demo_attacks.py
```

The demonstrations include:

1. **Ciphertext Tampering:** Attempts to modify encrypted share packets. AES-GCM authentication detects modifications.
2. **Cross-Session Replay:** Attempts to reuse a packet from another session. Session validation rejects the packet.
3. **Invalid Input Validation:** Attempts to submit values outside the supported prime field. Invalid values are rejected.

These demonstrations cover selected functional security cases and are not a complete penetration test.

## Automated Testing

Run the test suite:

bash

```bash
pytest -q
```

Recorded test result:

**11 passed, 3 warnings**

The test suite includes:

- Distributed integration testing.
- Participant node testing.
- Security feature testing.

## Performance Benchmarking

Run:

bash

```bash
python benchmark.py --iterations 25
```

Recorded benchmark results:

| Measurement | Result |
| --- | --- |
| Iterations | 25 |
| Minimum | 16.724 ms |
| Mean | 18.975 ms |
| Median | 18.493 ms |
| 95th Percentile | 23.272 ms |
| Maximum | 33.467 ms |

**Note:** These measurements represent local single-process protocol execution. They do not measure network latency or the performance of three independently hosted participant services.

## Project Documentation

Additional technical documentation is available in the `docs/` directory.

| File | Description |
| --- | --- |
| `architecture.md` | System architecture, data flow and mathematical explanation |
| `distributed_setup.md` | Configuration and execution of the three participant nodes |
| `key_lifecycle.md` | Cryptographic key generation, distribution, storage and lifecycle |
| `security_evaluation.md` | Security demonstrations, testing and performance discussion |
| `threat_model.md` | Threat model, security assumptions and trust boundaries |
| `course_presentation.md` | Presentation and viva preparation |

## Security Limitations

This project is an educational coursework prototype and is not intended for production salary processing.

Known limitations include:

- A 3-of-3 threshold requires all three participants.
- Pairwise encryption keys are manually provisioned.
- No complete participant authentication or authorization system.
- Session shares are stored in memory.
- No verifiable secret sharing.
- No Byzantine fault tolerance.
- No durable replay-protection database.
- No formal side-channel assessment.
- The attack demonstrations do not constitute a complete penetration test.
- Remote services require appropriate HTTPS/TLS configuration and network access controls.

The centralized Streamlit and FastAPI demonstrations receive all three original salaries in one process. Only the distributed implementation demonstrates independent participant submissions.

Do not use real confidential salary information without independent security review.

## Future Improvements

- Implement participant authentication and authorization.
- Introduce automated key enrollment and rotation.
- Add persistent and secure session storage.
- Implement verifiable secret sharing.
- Improve malicious-participant detection.
- Add durable replay protection.
- Perform more comprehensive security testing.
- Introduce distributed network performance benchmarking.
- Improve deployment monitoring and service recovery.

## Academic Information

**Course:** CS-3002 – Information Security

**Project:** Secure Salary Average Using Multi-Party Computation

**Core Algorithm:** Shamir Secret Sharing

**Programming Language:** Python

**Backend:** FastAPI

**Frontend:** HTML, CSS and JavaScript

**Cryptographic Library:** PyCryptodome

**Testing:** Pytest

**Deployment:** Render

## Contributors

- Usman Hashmi
- Asif Iqbal
  
## License

Developed as an academic project for educational and research purposes.

MIT open-source license has been selected.

One important point before publishing: Your report mentions exactly three group members, but only two names are listed. Add the third contributor if applicable.

Also, I'd keep `app.py` and `api.py` in the repository. They are useful for showing the evolution from the centralized demonstration to the actual distributed MPC implementation.
