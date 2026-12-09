
from Crypto.Util.number import getRandomRange

PRIME = (2 ** 127) - 1
PARTICIPANTS = 3


def split_secret(secret):
    if not isinstance(secret, int) or isinstance(secret, bool):
        raise ValueError("Salary must be an integer.")

    if secret < 0 or secret >= PRIME:
        raise ValueError("Invalid salary.")

    a = getRandomRange(0, PRIME)
    b = getRandomRange(0, PRIME)

    shares = []

    for x in range(1, PARTICIPANTS + 1):
        y = (secret + a * x + b * x * x) % PRIME
        shares.append((x, y))

    return shares


def aggregate_received_shares(received_shares):
    if len(received_shares) != PARTICIPANTS:
        raise ValueError("Exactly three shares are required.")

    positions = [x for x, y in received_shares]

    if len(set(positions)) != 1:
        raise ValueError("All shares must have the same position.")

    x = positions[0]

    if not isinstance(x, int) or not 1 <= x <= PARTICIPANTS:
        raise ValueError("Invalid share position.")

    total = 0

    for _, y in received_shares:
        if not isinstance(y, int) or not 0 <= y < PRIME:
            raise ValueError("Invalid share value.")
        total += y

    return (x, total % PRIME)


def reconstruct_secret(shares):
    if len(shares) != PARTICIPANTS:
        raise ValueError("Exactly three shares are required.")

    xs = [x for x, y in shares]

    if len(set(xs)) != PARTICIPANTS:
        raise ValueError("Share positions must be unique.")

    if any(not isinstance(x, int) or not 1 <= x <= PARTICIPANTS for x in xs):
        raise ValueError("Invalid share position.")

    if any(not isinstance(y, int) or not 0 <= y < PRIME for x, y in shares):
        raise ValueError("Invalid share value.")

    secret = 0

    for i, (xi, yi) in enumerate(shares):
        numerator = 1
        denominator = 1

        for j, (xj, _) in enumerate(shares):
            if i != j:
                numerator *= -xj
                denominator *= xi - xj

        lagrange = (
            numerator * pow(denominator % PRIME, -1, PRIME)
        ) % PRIME

        secret = (secret + yi * lagrange) % PRIME

    return secret


def secure_sum_demo(salaries):
    if len(salaries) != PARTICIPANTS:
        raise ValueError("Exactly three salaries are required.")

    all_shares = [split_secret(salary) for salary in salaries]

    aggregated_shares = []

    for receiver in range(PARTICIPANTS):
        received = [
            all_shares[sender][receiver]
            for sender in range(PARTICIPANTS)
        ]

        aggregated = aggregate_received_shares(received)
        aggregated_shares.append(aggregated)

    total = reconstruct_secret(aggregated_shares)
    average = total / PARTICIPANTS

    return total, average


if __name__ == "__main__":
    print("MPC SECURE SALARY CALCULATOR")

    salaries = []

    for i in range(PARTICIPANTS):
        salary = int(input(f"Enter salary for Participant {i + 1}: "))
        salaries.append(salary)

    total, average = secure_sum_demo(salaries)

    print("\nFINAL RESULTS")
    print("Total Combined Salary:", total)
    print("Average Salary:", average)

