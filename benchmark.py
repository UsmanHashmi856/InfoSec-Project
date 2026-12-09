import argparse
import json
import statistics
import time
from protocol import run_local_demo

def benchmark(iterations=25, salaries=None):
    if iterations < 1 or iterations > 10000:
        raise ValueError('iterations must be between 1 and 10000')
    salaries = salaries or [85000, 92000, 105000]
    samples = []
    expected = sum(salaries)
    for _ in range(iterations):
        start = time.perf_counter()
        total, average = run_local_demo(salaries)
        samples.append((time.perf_counter() - start) * 1000)
        if total != expected or abs(average - expected / 3) > 1e-9:
            raise RuntimeError('Unexpected aggregate result')
    ordered = sorted(samples)
    p95 = ordered[min(len(ordered) - 1, int(0.95 * len(ordered)))]
    return {'iterations': iterations, 'participants': 3, 'total_ms': {'min': round(min(samples), 3), 'mean': round(statistics.mean(samples), 3), 'median': round(statistics.median(samples), 3), 'p95': round(p95, 3), 'max': round(max(samples), 3)}, 'note': 'Local single-process end-to-end timing, not a network benchmark.'}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--iterations', type=int, default=25)
    print(json.dumps(benchmark(parser.parse_args().iterations), indent=2))
