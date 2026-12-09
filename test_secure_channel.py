
import unittest

from Crypto.Random import get_random_bytes

from secure_channel import encrypt_share, decrypt_share
from key_exchange import generate_key_pair, derive_shared_key


class TestSecureChannel(unittest.TestCase):

    def setUp(self):
        self.private_a, self.public_a = generate_key_pair()
        self.private_b, self.public_b = generate_key_pair()

        self.key_a = derive_shared_key(self.private_a, self.public_b)
        self.key_b = derive_shared_key(self.private_b, self.public_a)

        self.session_id = get_random_bytes(16)

    def test_encryption_decryption(self):
        share = (1, 123456789)

        encrypted = encrypt_share(
            share, self.key_a, 1, 2, self.session_id
        )

        decrypted = decrypt_share(
            encrypted, self.key_b, 1, 2, self.session_id
        )

        self.assertEqual(decrypted, share)

    def test_wrong_key(self):
        private_c, public_c = generate_key_pair()
        wrong_key = derive_shared_key(private_c, self.public_a)

        encrypted = encrypt_share(
            (1, 500), self.key_a, 1, 2, self.session_id
        )

        with self.assertRaises(ValueError):
            decrypt_share(
                encrypted, wrong_key, 1, 2, self.session_id
            )

    def test_tampering(self):
        encrypted = encrypt_share(
            (1, 500), self.key_a, 1, 2, self.session_id
        )

        encrypted["ciphertext"] = (
            encrypted["ciphertext"][:-1]
            + bytes([encrypted["ciphertext"][-1] ^ 1])
        )

        with self.assertRaises(ValueError):
            decrypt_share(
                encrypted, self.key_b, 1, 2, self.session_id
            )

    def test_wrong_receiver(self):
        encrypted = encrypt_share(
            (1, 500), self.key_a, 1, 2, self.session_id
        )

        with self.assertRaises(ValueError):
            decrypt_share(
                encrypted, self.key_b, 1, 3, self.session_id
            )

    def test_wrong_session(self):
        encrypted = encrypt_share(
            (1, 500), self.key_a, 1, 2, self.session_id
        )

        another_session = get_random_bytes(16)

        with self.assertRaises(ValueError):
            decrypt_share(
                encrypted, self.key_b, 1, 2, another_session
            )

    def test_modified_session_id(self):
        encrypted = encrypt_share(
            (1, 500), self.key_a, 1, 2, self.session_id
        )

        encrypted["session_id"] = get_random_bytes(16)

        with self.assertRaises(ValueError):
            decrypt_share(
                encrypted, self.key_b, 1, 2, self.session_id
            )


if __name__ == "__main__":
    unittest.main()
