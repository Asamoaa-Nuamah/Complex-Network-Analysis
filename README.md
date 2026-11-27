# Complex Network Analysis - Linear Threshold Model (LT)

A Python experiment framework for studying Linear Threshold (LT) diffusion on networks when additional nodes and bot-like nodes are added to a graph.

The project reads edge-list networks, selects seed nodes, adds nodes according to a chosen strategy, simulates influence diffusion, and exports the results to CSV. It can also generate summary charts from the collected experiments.

## Features

- Loads undirected graphs from edge-list (`.txt`) files with `igraph`.
- Supports multiple seed selection strategies:
  - `R` — random
  - `D` — degree
  - `EV` — eigenvector centrality
  - `KC` — k-core centrality
  - `PG` — PageRank
- Supports synthetic node expansion strategies:
  - `ER` — random attachment
  - `BA` — preferential attachment
  - `WS` — Watts–Strogatz-like local attachment with rewiring
  - `AP` — greedy AP bot placement
- Simulates diffusion using the Linear Threshold model.
- Runs parameter combinations and repetitions.
- Writes experiment results to `LT_EXP.csv`.
- Generates PNG charts in the `charts/` directory.

## Project Structure

```text
AP/
├── main.py             # Main experiment runner
├── config.py           # Networks and simulation parameters
├── ranking.py          # Seed-node ranking strategies
├── diffusion.py        # Linear Threshold diffusion model
├── add_nodes.py        # ER, BA, and WS node addition strategies
├── AP_greedy.py        # Greedy AP bot placement strategy
├── visual_charts.py    # Result plotting functions
├── LT_EXP.csv          # Generated experiment results
├── requirements.txt    # Python dependencies
├── sieci/              # Network edge-list files
└── charts/             # Generated charts
```

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

The project requires Python 3 with `igraph`, `pandas`, `numpy`, and `matplotlib`.

## Input Networks

Place undirected network edge lists in `sieci/`. Each file should contain one edge per line:

```text
0 1
0 2
1 3
```

Node IDs do not need to be consecutive in the input file, but `igraph.Graph.Read_Edgelist` loads the graph in the order encountered.

Configure which network files to run in `config.py`:

```python
folder_path = "./sieci/"
networks = range(1, 2)
```

With the example setting above, the program processes `sieci/1.txt`.

## Running an Experiment

From the project directory, run:

```bash
python main.py
```

The program will:

1. Load each configured network.
2. Initialize node attributes.
3. Rank nodes using the configured seed strategy.
4. Add nodes or bots using the configured strategies.
5. Run the Linear Threshold diffusion process.
6. Append all experiment rows to `LT_EXP.csv`.
7. Generate charts from `LT_EXP.csv`.

## Configuration

Edit `config.py` to control the experiment.

| Parameter        | Description                                   |
| ---------------- | --------------------------------------------- |
| `networks`       | Network IDs/files to process                  |
| `folder_path`    | Directory containing network edge lists       |
| `seed_strategy`  | Seed ranking methods                          |
| `seed_fractions` | Fractions of original nodes selected as seeds |
| `thresholds`     | Linear Threshold activation thresholds        |
| `p_node`         | Fraction of original nodes to add             |
| `p_edges`        | Edge budget multiplier for the added nodes    |
| `add_strategy`   | Node/bot addition methods                     |
| `ws_beta`        | Rewiring probability for the WS strategy      |
| `rep`            | Number of repetitions                         |

The current default configuration uses:

- Network `1.txt`
- Eigenvector-centrality seeds
- 0%, 1%, and 2% seed fractions
- A threshold of `0.5`
- 0%, 1%, and 2% added nodes
- Greedy `AP` bot placement
- One repetition

## Diffusion Model

Each node starts as infected or susceptible. Initially, selected seed nodes are infected at step 0.

At every step, a susceptible node becomes infected when the fraction of its infected neighbors is greater than or equal to the configured threshold:

```text
infected neighbors / all neighbors >= threshold
```

The process stops when no new nodes are infected or all nodes in the expanded graph are infected.

## AP Greedy Strategy

The `AP` strategy adds infected bot nodes. It estimates how many infected neighbors each susceptible node still needs, creates candidate targets, allocates bot edges across multiple randomized trials, and keeps the trial with the largest increase in infections over a four-step baseline simulation.

## Output Format

Results are stored in `LT_EXP.csv` with the following columns:

| Column          | Description                               |
| --------------- | ----------------------------------------- |
| `ID`            | Unique combination identifier             |
| `Sym`           | Repetition number                         |
| `graph`         | Source network filename                   |
| `add_strategy`  | Node or bot addition strategy             |
| `WS_Beta`       | WS rewiring probability, where applicable |
| `seed_strategy` | Seed selection strategy                   |
| `seed_pr`       | Seed fraction                             |
| `nodes_pr`      | Added-node fraction                       |
| `edges_pr`      | Added-edge fraction                       |
| `threshold`     | LT activation threshold                   |
| `steps`         | Number of diffusion steps                 |
| `inf`           | Final number of infected nodes            |
| `pr_inf`        | Percentage of infected nodes              |

## Charts

Running `main.py` creates these files in `charts/`:

- `final_infected_vs_seed_fraction.png`
- `final_infected_vs_threshold.png`
- `add_strategy_effect.png`

The chart module expects `LT_EXP.csv` to exist and contain the expected columns.
