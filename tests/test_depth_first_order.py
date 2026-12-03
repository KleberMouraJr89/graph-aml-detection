"""
Tests for DepthFirstOrder.

Run with:
    python3 -m pytest -v tests/test_depth_first_order.py
"""

import random

import pytest

from graphs.depth_first_order import DepthFirstOrder


# ---------------------------------------------------------------------------
# Example graph (same one simulated on paper)
#   0 -> 1 -> 3
#   0 -> 2
#   4 -> 2
# ---------------------------------------------------------------------------

EXAMPLE = {0: [1, 2], 1: [3], 2: [], 3: [], 4: [2]}


@pytest.mark.parametrize("recursive", [False, True])
def test_example_post(recursive):
    dfo = DepthFirstOrder(EXAMPLE, recursive=recursive)
    assert dfo.post() == [3, 1, 2, 0, 4]


@pytest.mark.parametrize("recursive", [False, True])
def test_example_reverse(recursive):
    dfo = DepthFirstOrder(EXAMPLE, recursive=recursive)
    assert dfo.reverse() == [4, 0, 2, 1, 3]


# ---------------------------------------------------------------------------
# Properties that must hold for ANY graph
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("recursive", [False, True])
def test_every_vertex_appears_once(recursive):
    dfo = DepthFirstOrder(EXAMPLE, recursive=recursive)
    assert sorted(dfo.post()) == sorted(EXAMPLE.keys())


@pytest.mark.parametrize("recursive", [False, True])
def test_reverse_is_post_backwards(recursive):
    dfo = DepthFirstOrder(EXAMPLE, recursive=recursive)
    assert dfo.reverse() == dfo.post()[::-1]


@pytest.mark.parametrize("recursive", [False, True])
def test_calling_twice_gives_same_result(recursive):
    dfo = DepthFirstOrder(EXAMPLE, recursive=recursive)
    assert dfo.post() == dfo.post()
    assert dfo.reverse() == dfo.reverse()


def test_dag_edges_finish_in_order():
    # In a graph WITHOUT cycles, for every edge v -> w,
    # v finishes AFTER w (v appears later in post order).
    dag = {0: [1, 2], 1: [3], 2: [3], 3: [], 4: [0, 3]}
    position = {v: i for i, v in enumerate(DepthFirstOrder(dag).post())}
    for v, neighbors in dag.items():
        for w in neighbors:
            assert position[v] > position[w], f"edge {v}->{w}"


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("recursive", [False, True])
def test_single_vertex(recursive):
    assert DepthFirstOrder({0: []}, recursive=recursive).post() == [0]


@pytest.mark.parametrize("recursive", [False, True])
def test_cycle_terminates(recursive):
    # 0 -> 1 -> 2 -> 0
    dfo = DepthFirstOrder({0: [1], 1: [2], 2: [0]}, recursive=recursive)
    assert dfo.post() == [2, 1, 0]


@pytest.mark.parametrize("recursive", [False, True])
def test_self_loop(recursive):
    assert DepthFirstOrder({0: [0]}, recursive=recursive).post() == [0]


@pytest.mark.parametrize("recursive", [False, True])
def test_parallel_edges(recursive):
    # Same transfer repeated: must not visit 1 twice
    assert DepthFirstOrder({0: [1, 1, 1], 1: []}, recursive=recursive).post() == [1, 0]


@pytest.mark.parametrize("recursive", [False, True])
def test_disconnected_graph(recursive):
    # Two separate pieces: 0 -> 1 and 2 -> 3
    dfo = DepthFirstOrder({0: [1], 1: [], 2: [3], 3: []}, recursive=recursive)
    assert dfo.post() == [1, 0, 3, 2]


def test_invalid_neighbor_raises():
    # 1 appears as a destination but is not a key
    with pytest.raises(ValueError):
        DepthFirstOrder({0: [1]})


# ---------------------------------------------------------------------------
# Iterative vs recursive, and networkx as oracle
# ---------------------------------------------------------------------------

def _random_graph(rng, n, p):
    return {v: [w for w in range(n) if rng.random() < p] for v in range(n)}


@pytest.mark.parametrize("seed", range(30))
def test_iterative_equals_recursive(seed):
    rng = random.Random(seed)
    g = _random_graph(rng, rng.randint(1, 25), rng.uniform(0.05, 0.3))
    it = DepthFirstOrder(g, recursive=False)
    rec = DepthFirstOrder(g, recursive=True)
    assert it.post() == rec.post()


@pytest.mark.parametrize("seed", range(30))
def test_matches_networkx(seed):
    nx = pytest.importorskip("networkx")
    rng = random.Random(seed)
    g = _random_graph(rng, rng.randint(1, 25), rng.uniform(0.05, 0.3))

    G = nx.DiGraph()
    G.add_nodes_from(g)  # same vertex order: 0..n-1
    G.add_edges_from((v, w) for v, adj in g.items() for w in adj)  # same neighbor order

    assert DepthFirstOrder(g).post() == list(nx.dfs_postorder_nodes(G))


# ---------------------------------------------------------------------------
# Long chain: iterative must not hit the recursion limit
# ---------------------------------------------------------------------------

def test_long_chain_iterative():
    n = 5000
    chain = {v: [v + 1] for v in range(n - 1)}
    chain[n - 1] = []
    post = DepthFirstOrder(chain).post()
    assert post == list(range(n - 1, -1, -1))