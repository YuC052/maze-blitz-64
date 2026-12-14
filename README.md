# maze-blitz-64

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/YuC052/maze-blitz-64/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/YuC052/maze-blitz-64/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz solver

`main.py` (Python 3.13, standard library only) reads each `/input/<id>.in`
batch (honouring `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`) and writes one
line per maze to `/output/<id>.out`: the minimum number of 4-directional
steps from `S` to `E`, or `-1` if unreachable. With no input files it reads
the same batch format from stdin and writes to stdout.

Approach: bidirectional BFS where each frontier is a Python big-int bitmask
(one bit per cell, zero border bits per row so shifts cannot wrap), expanded
with four shifts and masks per layer, always expanding the smaller frontier.
If frontiers stay tiny for many layers (a long thin corridor), it falls back
to a per-cell bidirectional BFS on a padded grid.
