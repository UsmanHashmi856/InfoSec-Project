"""Independent participant node for a three-process Shamir summation demo.

Each process receives only its owner's salary. Pairwise AES-GCM keys must be
provisioned out-of-band in MPC_PAIR_KEY_<low>_<high> environment variables.
This teaching implementation keeps session shares in memory and is not a
production service (no durable replay database, TLS termination, or identity
authority is included).
"""
import json
import os
import threading
import time
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, StrictInt
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

from mpc import PRIME, PARTICIPANTS, split_secret, aggregate_received_shares, reconstruct_secret

app = FastAPI(title="Distributed MPC Participant Node", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Public coursework frontend; restrict this for real deployments.
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
NODE_ID = int(os.getenv("MPC_PARTICIPANT_ID", "0"))
PEERS = json.loads(os.getenv("MPC_PEER_URLS", "{}"))
SESSION_TTL_SECONDS = int(os.getenv("MPC_SESSION_TTL_SECONDS", "1800"))
_sessions: dict[str, dict[str, Any]] = {}
_lock = threading.RLock()


def _validate_node() -> None:
    if NODE_ID not in (1, 2, 3):
        raise RuntimeError("Set MPC_PARTICIPANT_ID to 1, 2, or 3.")


def _pair_key(a: int, b: int) -> bytes:
    low, high = sorted((a, b))
    name = f"MPC_PAIR_KEY_{low}_{high}"
    raw = os.getenv(name, "")
    try:
        key = bytes.fromhex(raw)
    except ValueError as exc:
        raise RuntimeError(f"{name} must be a 64-character hex key.") from exc
    if len(key) != 32:
        raise RuntimeError(f"{name} must decode to exactly 32 bytes.")
    return key


def _aad(session_id: str, sender: int, receiver: int) -> bytes:
    return f"secure-salary-mpc:v1:{session_id}:{sender}:{receiver}".encode()


def encrypt_share(share: tuple[int, int], key: bytes, session_id: str, sender: int, receiver: int) -> dict:
    cipher = AES.new(key, AES.MODE_GCM)
    cipher.update(_aad(session_id, sender, receiver))
    plaintext = json.dumps({"x": share[0], "y": share[1]}, separators=(",", ":")).encode()
    ciphertext, tag = cipher.encrypt_and_digest(plaintext)
    return {"session_id": session_id, "sender_id": sender, "receiver_id": receiver,
            "nonce": cipher.nonce.hex(), "ciphertext": ciphertext.hex(), "tag": tag.hex()}


def decrypt_share(packet: dict, key: bytes, expected_session: str, sender: int, receiver: int) -> tuple[int, int]:
    if packet.get("session_id") != expected_session or packet.get("sender_id") != sender or packet.get("receiver_id") != receiver:
        raise ValueError("Share routing or session metadata mismatch.")
    try:
        cipher = AES.new(key, AES.MODE_GCM, nonce=bytes.fromhex(packet["nonce"]))
        cipher.update(_aad(expected_session, sender, receiver))
        raw = cipher.decrypt_and_verify(bytes.fromhex(packet["ciphertext"]), bytes.fromhex(packet["tag"]))
        item = json.loads(raw)
        x, y = item["x"], item["y"]
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise ValueError("Share authentication failed.") from exc
    if type(x) is not int or x != receiver or type(y) is not int or not 0 <= y < PRIME:
        raise ValueError("Invalid share contents.")
    return x, y


def _session(session_id: str) -> dict:
    now = time.time()
    with _lock:
        expired = [key for key, value in _sessions.items() if now - value["created"] > SESSION_TTL_SECONDS]
        for key in expired:
            del _sessions[key]
        return _sessions.setdefault(session_id, {"created": now, "shares": {}, "submitted": False})


class ReceiveShare(BaseModel):
    session_id: str = Field(min_length=16, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")
    sender_id: int = Field(ge=1, le=3)
    receiver_id: int = Field(ge=1, le=3)
    nonce: str
    ciphertext: str
    tag: str


class SubmitSalary(BaseModel):
    session_id: str = Field(min_length=16, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")
    salary: StrictInt = Field(ge=0, lt=PRIME)


@app.on_event("startup")
def startup_check():
    _validate_node()
    for peer in (1, 2, 3):
        if peer != NODE_ID:
            _pair_key(NODE_ID, peer)
            if str(peer) not in PEERS:
                raise RuntimeError(f"MPC_PEER_URLS must include participant {peer}.")


@app.get("/health")
def health():
    return {"status": "ok", "participant_id": NODE_ID, "mode": "independent-process"}


@app.post("/v1/participant/submit")
def submit_salary(request: SubmitSalary):
    """Accept one participant's own salary, split it, and send only encrypted shares."""
    _validate_node()
    state = _session(request.session_id)
    with _lock:
        if state["submitted"]:
            raise HTTPException(status_code=409, detail="This participant already submitted for this session.")
        state["submitted"] = True

    shares = split_secret(request.salary)
    state["shares"][NODE_ID] = shares[NODE_ID - 1]
    sent = []
    try:
        with httpx.Client(timeout=8.0) as client:
            for receiver in (1, 2, 3):
                if receiver == NODE_ID:
                    continue
                packet = encrypt_share(shares[receiver - 1], _pair_key(NODE_ID, receiver),
                                       request.session_id, NODE_ID, receiver)
                response = client.post(
                    PEERS[str(receiver)].rstrip("/") + "/v1/participant/receive-share",
                    json=packet,
                )
                response.raise_for_status()
                sent.append(receiver)
    except Exception as exc:
        # Keep the local submission marked as used: retrying with a new random
        # polynomial would mix sessions. The operator must create a new session.
        raise HTTPException(status_code=502, detail="Could not deliver encrypted shares; start a fresh session.") from exc

    return {"status": "shares_sent", "participant_id": NODE_ID,
            "recipients": sent, "session_id": request.session_id,
            "privacy_note": "This node sent encrypted shares, not the plaintext salary."}


@app.post("/v1/participant/receive-share")
def receive_share(request: ReceiveShare):
    _validate_node()
    if request.receiver_id != NODE_ID or request.sender_id == NODE_ID:
        raise HTTPException(status_code=400, detail="Invalid participant routing.")
    state = _session(request.session_id)
    with _lock:
        if request.sender_id in state["shares"]:
            raise HTTPException(status_code=409, detail="Duplicate participant share.")
    try:
        share = decrypt_share(request.model_dump(), _pair_key(NODE_ID, request.sender_id),
                              request.session_id, request.sender_id, NODE_ID)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail="Share authentication failed.") from exc
    with _lock:
        if request.sender_id in state["shares"]:
            raise HTTPException(status_code=409, detail="Duplicate participant share.")
        state["shares"][request.sender_id] = share
    return {"accepted": True, "participant_id": NODE_ID, "sender_id": request.sender_id}


@app.get("/v1/participant/aggregate-share/{session_id}")
def aggregate_share(session_id: str):
    _validate_node()
    state = _session(session_id)
    with _lock:
        if set(state["shares"]) != {1, 2, 3}:
            raise HTTPException(status_code=409, detail="Waiting for all three participant shares.")
        aggregate = aggregate_received_shares([state["shares"][sender] for sender in (1, 2, 3)])
    return {"participant_id": NODE_ID, "x": aggregate[0], "y": aggregate[1]}


@app.get("/v1/distributed/result/{session_id}")
def distributed_result(session_id: str):
    """Collect the three aggregate shares and reconstruct only the combined sum."""
    _validate_node()
    shares = []
    try:
        with httpx.Client(timeout=8.0) as client:
            for participant in (1, 2, 3):
                if participant == NODE_ID:
                    local_state = _session(session_id)
                    with _lock:
                        if set(local_state["shares"]) != {1, 2, 3}:
                            raise ValueError("Local participant is still waiting for shares.")
                        local_aggregate = aggregate_received_shares(
                            [local_state["shares"][sender] for sender in (1, 2, 3)]
                        )
                    shares.append(local_aggregate)
                    continue
                url = (PEERS[str(participant)].rstrip("/") +
                       f"/v1/participant/aggregate-share/{session_id}")
                response = client.get(url)
                response.raise_for_status()
                item = response.json()
                if item.get("participant_id") != participant or item.get("x") != participant:
                    raise ValueError("Invalid aggregate share response.")
                shares.append((item["x"], item["y"]))
    except Exception as exc:
        raise HTTPException(status_code=409, detail="All participants must receive all shares before finalization.") from exc
    try:
        total = reconstruct_secret(shares)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Aggregate reconstruction failed.") from exc
    return {"participants": 3, "total": total, "average": total / 3,
            "protocol": "Shamir Secret Sharing secure summation",
            "deployment_mode": "three independent participant processes",
            "privacy_note": "The coordinator reconstructs the aggregate sum, not individual salaries."}
