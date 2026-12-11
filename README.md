# Bus Architecture and Arbitration Simulator

A small, self-contained Python project that models several bus masters sharing one system bus. It supports fixed-priority and round-robin arbitration, runs a supplied workload, and reports the order and timing of transfers.

## Requirements

- Python 3.9 or newer
- No third-party packages

## Run it

Open a terminal in this folder and run:

```text
python main.py
```

Choose an arbitration policy and workload:

```text
python main.py --policy fixed --workload workloads/sample.json
python main.py --policy round-robin --workload workloads/sample.json
```

Open the visual timeline in a browser with:

```text
python gui.py
```

Fairness is Jain's index of each master's average wait (1.00 means equal waits).

Run the included tests with:

```text
python -m unittest discover -s tests -v
```

## Model assumptions

- There is one shared bus, so only one transfer can run at a time.
- Each request has a master name, arrival cycle, and positive transfer duration.
- A transfer cannot be interrupted once it starts.
- Fixed priority always selects the highest-priority waiting master. Lower priority numbers mean higher priority.
- Round-robin selects the next waiting master in the configured master order after the previous winner.
- If no request is ready, the bus stays idle until the next arrival.
- Waiting time is the number of cycles between a request's arrival and its transfer start.

The simulator is a teaching model. It does not model electrical timing, bus width, or transfer protocol details.

## Files

- `main.py` — command-line entry point and readable result table.
- `bus_simulator.py` — request validation, arbitration, simulation, and metrics.
- `workloads/sample.json` — example requests and priority order.
- `tests/test_bus_simulator.py` — basic behavior tests.

## Architecture

```text
 Workload JSON
      |
      v
 Request loader ---> Arbitration policy (fixed / round-robin)
                                  |
                                  v
                         Shared bus scheduler
                                  |
                                  v
                    Transfer timeline + metrics
```

## Interpreting the output

The transfer table shows start/end cycles and each master's wait. The summary reports total elapsed cycles, bus utilization, and average wait. Utilization is busy bus cycles divided by elapsed cycles.

For an experiment, run both policies on the same workload and compare their tables and average waits. Fixed priority may favor high-priority masters; round-robin generally shares access more evenly.
