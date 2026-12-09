"""Submit one salary to one independently running participant node.

Example:
  python distributed_client.py --participant 1 --url http://127.0.0.1:8001 --session demo_session_2026_01 --salary 85000
"""
import argparse
import httpx

parser = argparse.ArgumentParser(description="Submit one participant's salary to its own MPC node.")
parser.add_argument("--participant", type=int, choices=(1, 2, 3), required=True)
parser.add_argument("--url", required=True)
parser.add_argument("--session", required=True)
parser.add_argument("--salary", type=int, required=True)
args = parser.parse_args()

response = httpx.post(
    args.url.rstrip("/") + "/v1/participant/submit",
    json={"session_id": args.session, "salary": args.salary},
    timeout=15.0,
)
response.raise_for_status()
print(response.json())
