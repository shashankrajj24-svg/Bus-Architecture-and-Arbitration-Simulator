"""Run the bus arbitration simulator from a JSON workload."""

import argparse
import json
from pathlib import Path

from bus_simulator import Request, fairness, simulate, summarize


def load_workload(path: Path):
    with path.open("r", encoding="utf-8") as workload_file:
        data = json.load(workload_file)
    masters = data["masters"]
    requests = [Request(**item) for item in data["requests"]]
    priorities = data.get("priorities", {})
    return masters, requests, priorities


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulate shared-bus arbitration.")
    parser.add_argument("--policy", choices=("fixed", "round-robin", "both"), default="both")
    parser.add_argument(
        "--workload", type=Path,
        default=Path(__file__).parent / "workloads" / "sample.json",
        help="path to a workload JSON file",
    )
    args = parser.parse_args()

    try:
        masters, requests, priorities = load_workload(args.workload)
        policies = ("fixed", "round-robin") if args.policy == "both" else (args.policy,)
        for policy in policies:
            transfers = simulate(requests, masters, policy, priorities)
            metrics = summarize(transfers)
            print("\nPolicy: {}".format(policy))
            print("{:<6} {:>7} {:>7} {:>7} {:>7}".format("Master", "Arrival", "Start", "End", "Wait"))
            print("-" * 38)
            for item in transfers:
                print("{:<6} {:>7} {:>7} {:>7} {:>7}".format(
                    item.master, item.arrival, item.start, item.end, item.wait
                ))
            print("Elapsed cycles: {}".format(metrics["elapsed_cycles"]))
            print("Busy bus cycles: {}".format(metrics["busy_cycles"]))
            print("Bus utilization: {:.1f}%".format(metrics["utilization_percent"]))
            print("Average wait: {:.2f} cycles".format(metrics["average_wait"]))
            averages, index = fairness(transfers)
            for master, wait in sorted(averages.items()):
                print("  {} average wait: {:.2f} cycles".format(master, wait))
            print("Fairness (Jain's index of waits): {:.2f}".format(index))
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
