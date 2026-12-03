import pytest

from graphs.DirectedCycle import DirectedCycle


# Every test runs in both modes: recursive and iterative
@pytest.fixture(params=[True, False], ids=["recursive", "iterative"])
def recursive(request):
    return request.param


def is_valid_cycle(graph, cycle):
    """Cycle must close on itself and every step must be a real edge."""
    if cycle[0] != cycle[-1]:
        return False
    return all(b in graph[a] for a, b in zip(cycle, cycle[1:]))


# ---------------------------------------------------------------
# No cycle
# ---------------------------------------------------------------

def test_dag_has_no_cycle(recursive):
    dc = DirectedCycle({0: [1], 1: [2], 2: []}, recursive=recursive)
    assert not dc.has_cycle()
    assert dc.cycle() is None


def test_cross_edge_is_not_a_cycle(recursive):
    # 2 -> 1 reaches a vertex that is already finished
    dc = DirectedCycle({0: [1, 2], 1: [], 2: [1]}, recursive=recursive)
    assert not dc.has_cycle()


def test_diamond_has_no_cycle(recursive):
    dc = DirectedCycle({0: [1, 2], 1: [3], 2: [3], 3: []}, recursive=recursive)
    assert not dc.has_cycle()


# ---------------------------------------------------------------
# With cycle
# ---------------------------------------------------------------

def test_simple_cycle(recursive):
    dc = DirectedCycle({0: [1], 1: [2], 2: [0]}, recursive=recursive)
    assert dc.has_cycle()
    assert dc.cycle() == [0, 1, 2, 0]


def test_self_loop(recursive):
    dc = DirectedCycle({0: [0]}, recursive=recursive)
    assert dc.cycle() == [0, 0]


def test_cycle_after_tail(recursive):
    # 0 is not part of the cycle
    dc = DirectedCycle({0: [1], 1: [2], 2: [3], 3: [1]}, recursive=recursive)
    assert dc.cycle() == [1, 2, 3, 1]


def test_cycle_in_second_component(recursive):
    graph = {0: [1], 1: [], 2: [3], 3: [2]}
    dc = DirectedCycle(graph, recursive=recursive)
    assert dc.has_cycle()
    assert is_valid_cycle(graph, dc.cycle())


def test_returned_cycle_is_valid(recursive):
    graph = {0: [1, 2], 1: [3], 2: [3], 3: [4], 4: [1]}
    dc = DirectedCycle(graph, recursive=recursive)
    assert is_valid_cycle(graph, dc.cycle())


# ---------------------------------------------------------------
# API behavior
# ---------------------------------------------------------------

def test_cycle_returns_a_copy():
    dc = DirectedCycle({0: [1], 1: [0]})
    c = dc.cycle()
    c.append(99)
    assert 99 not in dc.cycle()


def test_invalid_neighbor_raises():
    # vertex 5 does not exist as a key
    with pytest.raises(ValueError):
        DirectedCycle({0: [5]})


def test_iterative_handles_deep_graph():
    # deeper than Python's default recursion limit (1000)
    n = 5000
    graph = {i: [i + 1] for i in range(n - 1)}
    graph[n - 1] = [0]
    dc = DirectedCycle(graph, recursive=False)
    assert len(dc.cycle()) == n + 1