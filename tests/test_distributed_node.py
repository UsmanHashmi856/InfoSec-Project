import pytest
from Crypto.Random import get_random_bytes
from distributed_node import encrypt_share, decrypt_share


def test_pairwise_packet_round_trip():
    key = get_random_bytes(32)
    packet = encrypt_share((2, 123456), key, "test_session_0001", 1, 2)
    assert decrypt_share(packet, key, "test_session_0001", 1, 2) == (2, 123456)


def test_tampered_packet_rejected():
    key = get_random_bytes(32)
    packet = encrypt_share((3, 98765), key, "test_session_0002", 2, 3)
    packet["ciphertext"] = ("00" if packet["ciphertext"][:2] != "00" else "ff") + packet["ciphertext"][2:]
    with pytest.raises(ValueError):
        decrypt_share(packet, key, "test_session_0002", 2, 3)


def test_packet_cannot_be_replayed_across_sessions():
    key = get_random_bytes(32)
    packet = encrypt_share((1, 456), key, "test_session_0003", 3, 1)
    with pytest.raises(ValueError):
        decrypt_share(packet, key, "test_session_0004", 3, 1)
