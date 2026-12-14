[![Minimum Vertex Cover: Fast Exact Graph Kernel](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![Rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/khaliefk/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard)
[![Reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/khaliefk/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd

Exact minimum vertex cover for batches of up to 64 undirected graphs with
up to 40 vertices each. Least CPU time wins, so `main.py` is built around
bitmask operations and spends its time in one branch and bound search.

## How it works

Minimum vertex cover size is `n` minus the maximum independent set size.
An independent set in the graph is a clique in the complement graph, and
the search looks for that clique.

Before searching, the solver removes isolated vertices, applies leaf
reduction on sparse graphs (some maximum independent set contains every
leaf, so the leaf is taken and its neighbour dropped), and splits the
graph into connected components that are solved separately.

Each component is searched with a Tomita-style maximum clique branch and
bound on the complement: greedy colouring of the remaining vertices gives
an upper bound for every branch, and branches that cannot beat the best
clique found are pruned. Sparse components are relabelled first, in
reverse complement-degeneracy order, so colouring picks
high-complement-degree vertices early and the bound stays tight. Four
greedy cliques from the first vertices seed the incumbent.

Duplicate edges need no special handling. Adjacency is stored as one
bitmask per vertex, so a repeated edge sets a bit that is already set.

## Input and output

The program reads the only file in `/input` (`<id>.in`) and writes one
integer per graph to `/output/<id>.out`. Input format: `T`, then for each
graph a line `N M` followed by `M` lines `u v`. With no `/input`
directory it reads standard input and writes standard output instead,
which makes the sample check work:

```text
3
5 5
0 1
1 2
2 3
3 4
4 0
4 6
0 1
0 2
0 3
1 2
1 3
2 3
4 3
0 1
1 2
2 3
```

Output:

```text
3
3
2
```

## Running

```sh
python3 -P -s main.py
```

Python 3 standard library only, no network.

## Bounty

Entry for [Minimum Vertex Cover: Fast Exact Graph Kernel](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
on make.fun. Exact answers only; among entries that pass every hidden
test, the least CPU time wins.

## License

MIT. See [LICENSE](LICENSE).
