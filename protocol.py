
from Crypto.Random import get_random_bytes

from mpc import (
    PRIME,
    split_secret,
    aggregate_received_shares,
    reconstruct_secret
)

from key_exchange import generate_key_pair, derive_shared_key

from secure_channel import encrypt_share, decrypt_share

from authentication import (
    generate_signing_key_pair,
    sign_exchange_key,
    verify_exchange_key
)


def verify_participant_keys(ecdh_public_keys, signatures, signing_public_keys):
    expected_ids = {1, 2, 3}

    if (
        set(ecdh_public_keys) != expected_ids
        or set(signatures) != expected_ids
        or set(signing_public_keys) != expected_ids
    ):
        raise ValueError("All three participant keys are required.")

    for participant_id in range(1, 4):
        valid = verify_exchange_key(
            participant_id,
            ecdh_public_keys[participant_id],
            signatures[participant_id],
            signing_public_keys[participant_id]
        )

        if not valid:
            raise ValueError(
                f"Authentication failed for participant {participant_id}."
            )

    return ecdh_public_keys


def create_outgoing_shares(
    salary, sender_id, private_key, public_keys, session_id
):
    if sender_id not in (1, 2, 3):
        raise ValueError("Invalid participant ID.")

    shares = split_secret(salary)
    outgoing = {}

    for receiver_id in range(1, 4):
        if receiver_id == sender_id:
            continue

        shared_key = derive_shared_key(
            private_key,
            public_keys[receiver_id]
        )

        outgoing[receiver_id] = encrypt_share(
            shares[receiver_id - 1],
            shared_key,
            sender_id,
            receiver_id,
            session_id
        )

    return shares[sender_id - 1], outgoing


def receive_share(
    packet,
    sender_id,
    receiver_id,
    private_key,
    sender_public_key,
    session_id,
    received_senders
):
    if sender_id not in (1, 2, 3) or receiver_id not in (1, 2, 3):
        raise ValueError("Invalid participant ID.")

    if sender_id == receiver_id:
        raise ValueError("Sender and receiver must be different.")

    if sender_id in received_senders:
        raise ValueError("Duplicate share received from this participant.")

    shared_key = derive_shared_key(
        private_key,
        sender_public_key
    )

    share = decrypt_share(
        packet,
        shared_key,
        sender_id,
        receiver_id,
        session_id
    )

    if share[0] != receiver_id:
        raise ValueError("Share belongs to another participant.")

    received_senders.add(sender_id)

    return share


def aggregate_participant_shares(received_shares):
    return aggregate_received_shares(received_shares)


def calculate_final_result(aggregated_shares):
    total = reconstruct_secret(aggregated_shares)
    average = total / 3

    return total, average


def run_local_demo(salaries):
    if not isinstance(salaries, (list, tuple)) or len(salaries) != 3:
        raise ValueError("Exactly three salaries are required.")

    for salary in salaries:
        if (
            not isinstance(salary, int)
            or isinstance(salary, bool)
            or salary < 0
            or salary >= PRIME
        ):
            raise ValueError("All salaries must be valid non-negative integers.")

    if sum(salaries) >= PRIME:
        raise ValueError("Combined salary exceeds the supported limit.")

    session_id = get_random_bytes(16)

    private_keys = {}
    public_keys = {}
    signing_private_keys = {}
    signing_public_keys = {}
    signatures = {}

    for participant in range(1, 4):
        private_keys[participant], public_keys[participant] = (
            generate_key_pair()
        )

        (
            signing_private_keys[participant],
            signing_public_keys[participant]
        ) = generate_signing_key_pair()

        signatures[participant] = sign_exchange_key(
            participant,
            public_keys[participant],
            signing_private_keys[participant]
        )

    verified_keys = verify_participant_keys(
        public_keys,
        signatures,
        signing_public_keys
    )

    local_shares = {}
    outgoing_packets = {}

    for sender in range(1, 4):
        local_shares[sender], outgoing_packets[sender] = (
            create_outgoing_shares(
                salaries[sender - 1],
                sender,
                private_keys[sender],
                verified_keys,
                session_id
            )
        )

    aggregated_shares = []

    for receiver in range(1, 4):
        received = [local_shares[receiver]]
        received_senders = set()

        for sender in range(1, 4):
            if sender == receiver:
                continue

            share = receive_share(
                outgoing_packets[sender][receiver],
                sender,
                receiver,
                private_keys[receiver],
                verified_keys[sender],
                session_id,
                received_senders
            )

            received.append(share)

        aggregated_shares.append(
            aggregate_participant_shares(received)
        )

    return calculate_final_result(aggregated_shares)
