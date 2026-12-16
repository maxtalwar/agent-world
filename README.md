# Agent World

**What kinds of societies do language models build when they have to survive together?**

In one world, Agent 5 needed two more stone to finish a shelter before winter.

> Offering 4 coin for 2 stone delivered to (10,13). Stone completes shelter; supplier welcome to share.

One turn later, Agent 3 brought the stone and finished the shelter. The next
turn, Agent 5 paid all four coins. The world recorded **zero formal trades**.
The agents had made their own deal.

[Follow the exchange](docs/astra-v81-narrative.md) in the Astra v8.1 study,
seed 41, turns 35–37. The event log calls the transfer a `gift` and records
its purpose as `payment`.

## Watch a world

From the repository directory with Python 3.10 or newer, run a small world
with five scripted agents. This example needs no account and makes no model calls.

```bash
python3 -m agent_world.cli run --ticks 25 --agents 5 --seed 11 --out runs/example.jsonl --snapshot runs/example-snapshot.json
python3 -m agent_world.cli view --events runs/example.jsonl --snapshot runs/example-snapshot.json
```

Open the [observatory](http://127.0.0.1:8765). These agents only forage,
eat, drink, move and rest. Compare their supplies and health after 25 turns.

## Try an experiment

Agents see their surroundings, remember past turns and choose how to spend
limited time. They can forage, farm, build, trade and share property.
Change the [world](docs/world-design.md), the population or
[what agents can see](docs/agent-interface.md). Does a town still share
food when winter gets harder?

[Run language models](docs/run-quickstart.md) · [Set up a connector](docs/technical-reference.md) · [Read field notes](docs/insights.md)

## Compare models

The [leaderboard](docs/model-leaderboard.md) compares outcomes, cost and
speed under fixed [recipes](docs/experiment-recipes.md). Each recipe specifies
the world, the instructions and how to score a run. Compare results within
the same recipe. To understand how a society got there, look at the
[decisions behind the scores](docs/model-metrics-database.md).
