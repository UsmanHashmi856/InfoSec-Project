
import unittest

from mpc import (
    split_secret,
    aggregate_received_shares,
    reconstruct_secret,
    secure_sum_demo
)


class TestMPC(unittest.TestCase):

    def test_secret_sharing(self):
        secret = 12345
        shares = split_secret(secret)

        self.assertEqual(len(shares), 3)
        self.assertEqual(reconstruct_secret(shares), secret)

    def test_secure_aggregation(self):
        salaries = [100, 200, 300]

        all_shares = [split_secret(salary) for salary in salaries]

        aggregated_shares = []

        for i in range(3):
            received = [shares[i] for shares in all_shares]
            aggregated_shares.append(
                aggregate_received_shares(received)
            )

        self.assertEqual(reconstruct_secret(aggregated_shares), 600)

    def test_salary_calculation(self):
        total, average = secure_sum_demo([100000, 150000, 200000])

        self.assertEqual(total, 450000)
        self.assertEqual(average, 150000)

    def test_invalid_secret(self):
        with self.assertRaises(ValueError):
            split_secret(-100)

    def test_insufficient_shares(self):
        with self.assertRaises(ValueError):
            reconstruct_secret([(1, 100), (2, 200)])


if __name__ == "__main__":
    unittest.main()
