
from Crypto.Hash import SHA256
from Crypto.PublicKey import ECC
from Crypto.Signature import DSS


def generate_signing_key_pair():
    private_key = ECC.generate(curve="P-256")
    public_key = private_key.public_key()

    return private_key, public_key


def get_exchange_message(participant_id, ecdh_public_key):
    if not isinstance(participant_id, int) or isinstance(participant_id, bool):
        raise ValueError("Invalid participant ID.")

    if not 1 <= participant_id <= 3:
        raise ValueError("Invalid participant ID.")

    public_key_data = ecdh_public_key.export_key(format="DER")

    return (
        b"MPC-SALARY-ECDH-v1:"
        + str(participant_id).encode()
        + b":"
        + public_key_data
    )


def sign_exchange_key(participant_id, ecdh_public_key, signing_private_key):
    message = get_exchange_message(participant_id, ecdh_public_key)
    digest = SHA256.new(message)

    signer = DSS.new(signing_private_key, "fips-186-3")

    return signer.sign(digest)


def verify_exchange_key(
    participant_id,
    ecdh_public_key,
    signature,
    signing_public_key
):
    message = get_exchange_message(participant_id, ecdh_public_key)
    digest = SHA256.new(message)

    verifier = DSS.new(signing_public_key, "fips-186-3")

    try:
        verifier.verify(digest, signature)
        return True
    except ValueError:
        return False
