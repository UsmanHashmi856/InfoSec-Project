
import unittest

from authentication import (
    generate_signing_key_pair,
    sign_exchange_key,
    verify_exchange_key
)

from key_exchange import generate_key_pair


class TestAuthentication(unittest.TestCase):

    def setUp(self):
        self.signing_private, self.signing_public = (
            generate_signing_key_pair()
        )

        self.ecdh_private, self.ecdh_public = generate_key_pair()

    def test_valid_signature(self):
        signature = sign_exchange_key(
            1,
            self.ecdh_public,
            self.signing_private
        )

        result = verify_exchange_key(
            1,
            self.ecdh_public,
            signature,
            self.signing_public
        )

        self.assertTrue(result)

    def test_wrong_signing_key(self):
        private_b, public_b = generate_signing_key_pair()

        signature = sign_exchange_key(
            1,
            self.ecdh_public,
            private_b
        )

        result = verify_exchange_key(
            1,
            self.ecdh_public,
            signature,
            self.signing_public
        )

        self.assertFalse(result)

    def test_modified_exchange_key(self):
        private_b, public_b = generate_key_pair()

        signature = sign_exchange_key(
            1,
            self.ecdh_public,
            self.signing_private
        )

        result = verify_exchange_key(
            1,
            public_b,
            signature,
            self.signing_public
        )

        self.assertFalse(result)

    def test_modified_participant_id(self):
        signature = sign_exchange_key(
            1,
            self.ecdh_public,
            self.signing_private
        )

        result = verify_exchange_key(
            2,
            self.ecdh_public,
            signature,
            self.signing_public
        )

        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
