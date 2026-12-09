
from Crypto.PublicKey import ECC
from Crypto.Protocol.DH import key_agreement
from Crypto.Hash import SHA256
from Crypto.Protocol.KDF import HKDF


def generate_key_pair():
    private_key = ECC.generate(curve="P-256")
    public_key = private_key.public_key()

    return private_key, public_key


def derive_shared_key(private_key, peer_public_key):
    shared_secret = key_agreement(
        static_priv=private_key,
        static_pub=peer_public_key,
        kdf=lambda x: HKDF(
            x,
            32,
            b"MPC-SALARY-SESSION",
            SHA256
        )
    )

    return shared_secret
