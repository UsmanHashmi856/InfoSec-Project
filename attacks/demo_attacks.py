from Crypto.Random import get_random_bytes
from mpc import PRIME, split_secret
from secure_channel import encrypt_share, decrypt_share

def demo_tampering():
    key, session = get_random_bytes(32), get_random_bytes(16)
    packet = encrypt_share((1, 123456), key, 1, 2, session)
    changed = dict(packet)
    changed['ciphertext'] = bytes([packet['ciphertext'][0] ^ 1]) + packet['ciphertext'][1:]
    try:
        decrypt_share(changed, key, 1, 2, session)
    except ValueError:
        return {'attack': 'ciphertext tampering', 'blocked': True, 'defense': 'AES-GCM authentication tag'}
    return {'attack': 'ciphertext tampering', 'blocked': False}

def demo_replay():
    key, old_session, new_session = get_random_bytes(32), get_random_bytes(16), get_random_bytes(16)
    packet = encrypt_share((2, 98765), key, 1, 3, old_session)
    try:
        decrypt_share(packet, key, 1, 3, new_session)
    except ValueError:
        return {'attack': 'cross-session replay', 'blocked': True, 'defense': 'session binding'}
    return {'attack': 'cross-session replay', 'blocked': False}

def demo_invalid_input():
    try:
        split_secret(PRIME)
    except ValueError:
        return {'attack': 'out-of-field salary', 'blocked': True, 'defense': 'field range validation'}
    return {'attack': 'out-of-field salary', 'blocked': False}

def run_all():
    return [demo_tampering(), demo_replay(), demo_invalid_input()]

if __name__ == '__main__':
    for item in run_all():
        print(item)
