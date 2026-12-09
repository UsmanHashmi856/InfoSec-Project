"""End-to-end test with three real Uvicorn participant processes."""
import os
import socket
import subprocess
import sys
import time
import uuid

import httpx


def _free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def test_three_independent_nodes_complete_secure_sum():
    ports = [_free_port() for _ in range(3)]
    urls = {str(i + 1): f"http://127.0.0.1:{ports[i]}" for i in range(3)}
    pair_keys = {
        "MPC_PAIR_KEY_1_2": "11" * 32,
        "MPC_PAIR_KEY_1_3": "22" * 32,
        "MPC_PAIR_KEY_2_3": "33" * 32,
    }
    processes = []

    try:
        for participant in (1, 2, 3):
            env = os.environ.copy()
            env["MPC_PARTICIPANT_ID"] = str(participant)
            env["MPC_PEER_URLS"] = __import__("json").dumps(
                {key: value for key, value in urls.items() if int(key) != participant}
            )
            for name, value in pair_keys.items():
                low, high = map(int, name.rsplit("_", 2)[-2:])
                if participant in (low, high):
                    env[name] = value
            process = subprocess.Popen(
                [
                    sys.executable, "-m", "uvicorn", "distributed_node:app",
                    "--host", "127.0.0.1", "--port", str(ports[participant - 1]),
                ],
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            processes.append(process)

        with httpx.Client(timeout=2.0) as client:
            deadline = time.time() + 20
            ready = set()
            while time.time() < deadline and len(ready) < 3:
                for index, url in enumerate(urls.values(), start=1):
                    if index in ready:
                        continue
                    try:
                        response = client.get(url + "/health")
                        if response.status_code == 200 and response.json()["participant_id"] == index:
                            ready.add(index)
                    except httpx.HTTPError:
                        pass
                if len(ready) < 3:
                    time.sleep(0.15)
            assert ready == {1, 2, 3}, "Participant processes did not become healthy."

            session = "integration_" + uuid.uuid4().hex
            salaries = [85000, 92000, 105000]
            for participant, salary in enumerate(salaries, start=1):
                response = client.post(
                    urls[str(participant)] + "/v1/participant/submit",
                    json={"session_id": session, "salary": salary},
                )
                assert response.status_code == 200, response.text

            result = client.get(urls["1"] + f"/v1/distributed/result/{session}")
            assert result.status_code == 200, result.text
            payload = result.json()
            assert payload["total"] == sum(salaries)
            assert payload["average"] == sum(salaries) / 3
            assert payload["deployment_mode"] == "three independent participant processes"
    finally:
        for process in processes:
            process.terminate()
        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
