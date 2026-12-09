
import unittest

from key_exchange import generate_key_pair, derive_shared_key


class TestKeyExchange(unittest.TestCase):

    def test_shared_key_agreement(self):
        private_a, public_a = generate_key_pair()
        private_b, public_b = generate_key_pair()

        key_a = derive_shared_key(private_a, public_b)
        key_b = derive_shared_key(private_b, public_a)

        self.assertEqual(key_a, key_b)
        self.assertEqual(len(key_a), 32)

    def test_different_participants(self):
        private_a, public_a = generate_key_pair()
        private_b, public_b = generate_key_pair()

        private_c, public_c = generate_key_pair()

        key_a = derive_shared_key(private_a, public_b)
        key_c = derive_shared_key(private_c, public_a)

        self.assertNotEqual(key_a, key_c)


if __name__ == "__main__":
    unittest.main()
