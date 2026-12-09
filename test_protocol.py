
import unittest

from Crypto.Random import get_random_bytes

from key_exchange import generate_key_pair

from authentication import (
    generate_signing_key_pair,
    sign_exchange_key
)

from protocol import (
    verify_participant_keys,
    create_outgoing_shares,
    receive_share,
    aggregate_participant_shares,
    calculate_final_result,
    run_local_demo
)


class TestProtocol(unittest.TestCase):

    def setUp(self):
        self.private_keys = {}
        self.public_keys = {}
        self.signing_private_keys = {}
        self.signing_public_keys = {}
        self.signatures = {}

        for participant in range(1, 4):
            self.private_keys[participant], self.public_keys[participant] = (
                generate_key_pair()
            )

            (
                self.signing_private_keys[participant],
                self.signing_public_keys[participant]
            ) = generate_signing_key_pair()

            self.signatures[participant] = sign_exchange_key(
                participant,
                self.public_keys[participant],
                self.signing_private_keys[participant]
            )

        self.session_id = get_random_bytes(16)

    def test_complete_protocol(self):
        verified_keys = verify_participant_keys(
            self.public_keys,
            self.signatures,
            self.signing_public_keys
        )

        salaries = {
            1: 100000,
            2: 150000,
            3: 200000
        }

        local_shares = {}
        outgoing_packets = {}

        for sender in range(1, 4):
            local_shares[sender], outgoing_packets[sender] = (
                create_outgoing_shares(
                    salaries[sender],
                    sender,
                    self.private_keys[sender],
                    verified_keys,
                    self.session_id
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
                    self.private_keys[receiver],
                    verified_keys[sender],
                    self.session_id,
                    received_senders
                )

                received.append(share)

            aggregated_shares.append(
                aggregate_participant_shares(received)
            )

        total, average = calculate_final_result(aggregated_shares)

        self.assertEqual(total, 450000)
        self.assertEqual(average, 150000)

    def test_invalid_participant(self):
        with self.assertRaises(ValueError):
            create_outgoing_shares(
                100000,
                4,
                self.private_keys[1],
                self.public_keys,
                self.session_id
            )

    def test_reject_modified_public_key(self):
        modified_keys = self.public_keys.copy()
        _, modified_keys[2] = generate_key_pair()

        with self.assertRaises(ValueError):
            verify_participant_keys(
                modified_keys,
                self.signatures,
                self.signing_public_keys
            )

    def test_local_demo(self):
        total, average = run_local_demo(
            [100000, 150000, 200000]
        )

        self.assertEqual(total, 450000)
        self.assertEqual(average, 150000)

    def test_local_demo_invalid_count(self):
        with self.assertRaises(ValueError):
            run_local_demo([100000, 150000])

    def test_local_demo_invalid_salary(self):
        with self.assertRaises(ValueError):
            run_local_demo([100000, -500, 200000])

    def test_local_demo_invalid_type(self):
        with self.assertRaises(ValueError):
            run_local_demo([100000, "150000", 200000])

    def test_duplicate_share_rejected(self):
        verified_keys = verify_participant_keys(
            self.public_keys,
            self.signatures,
            self.signing_public_keys
        )

        _, outgoing = create_outgoing_shares(
            100000,
            1,
            self.private_keys[1],
            verified_keys,
            self.session_id
        )

        received_senders = set()

        receive_share(
            outgoing[2],
            1,
            2,
            self.private_keys[2],
            verified_keys[1],
            self.session_id,
            received_senders
        )

        with self.assertRaises(ValueError):
            receive_share(
                outgoing[2],
                1,
                2,
                self.private_keys[2],
                verified_keys[1],
                self.session_id,
                received_senders
            )


if __name__ == "__main__":
    unittest.main()
