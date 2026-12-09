
import json

from Crypto.Cipher import AES


def check_session_id(session_id):
    if not isinstance(session_id, bytes) or len(session_id) != 16:
        raise ValueError("Invalid session ID.")


def encrypt_share(share, key, sender_id, receiver_id, session_id):
    if not isinstance(key, bytes) or len(key) != 32:
        raise ValueError("Invalid encryption key.")

    check_session_id(session_id)

    data = json.dumps({
        "x": share[0],
        "y": share[1]
    }).encode()

    aad = (
        f"{sender_id}:{receiver_id}:".encode()
        + session_id
    )

    cipher = AES.new(key, AES.MODE_GCM)
    cipher.update(aad)

    ciphertext, tag = cipher.encrypt_and_digest(data)

    return {
        "nonce": cipher.nonce,
        "ciphertext": ciphertext,
        "tag": tag,
        "session_id": session_id
    }


def decrypt_share(encrypted_data, key, sender_id, receiver_id, session_id):
    if not isinstance(key, bytes) or len(key) != 32:
        raise ValueError("Invalid encryption key.")

    check_session_id(session_id)

    if not isinstance(encrypted_data, dict):
        raise ValueError("Invalid encrypted packet.")

    required_fields = {"nonce", "ciphertext", "tag", "session_id"}

    if not required_fields.issubset(encrypted_data):
        raise ValueError("Incomplete encrypted packet.")

    if encrypted_data["session_id"] != session_id:
        raise ValueError("Share belongs to another session.")

    aad = (
        f"{sender_id}:{receiver_id}:".encode()
        + session_id
    )

    try:
        cipher = AES.new(
            key,
            AES.MODE_GCM,
            nonce=encrypted_data["nonce"]
        )

        cipher.update(aad)

        plaintext = cipher.decrypt_and_verify(
            encrypted_data["ciphertext"],
            encrypted_data["tag"]
        )

        data = json.loads(plaintext)

        return (data["x"], data["y"])

    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        raise ValueError("Share authentication failed.")
