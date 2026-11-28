"""Cellular-automaton routing (Kruhn 2010) checks."""

from collections import deque

import numpy as np
import pytest

from maglev_sim.routing import distance_field, neighbours4, route


def bfs(rows, cols, start, present):
    dist = {start: 0}
    q = deque([start])
    while q:
        t = q.popleft()
        for k in neighbours4(t, rows, cols, present):
            if k not in dist:
                dist[k] = dist[t] + 1
                q.append(k)
    return dist


@pytest.mark.parametrize("rows,cols,missing", [(3, 3, set()), (4, 5, {6, 7, 12}), (1, 4, set())])
def test_every_pair_takes_a_shortest_route(rows, cols, missing):
    present = set(range(rows * cols)) - missing
    for dest in present:
        d, rounds = distance_field(rows, cols, dest, present=present)
        truth = bfs(rows, cols, dest, present)
        assert rounds == max(truth.values())  # converges in (eccentricity) neighbour rounds
        for s in present:
            p = route(rows, cols, s, dest, present=present)
            assert p[0] == s and p[-1] == dest and len(p) - 1 == truth[s] == d[s]
            assert all(b in neighbours4(a, rows, cols, present) for a, b in zip(p, p[1:]))


def test_penalty_sends_oncoming_traffic_around():
    a = route(3, 3, 3, 5)  # along the middle row
    assert a == [3, 4, 5]
    b = route(3, 3, 5, 3, penalty={t: 5.0 for t in a[1:]})
    assert 4 not in b and b[0] == 5 and b[-1] == 3


def test_unreachable_tile_raises():
    with pytest.raises(ValueError):
        route(1, 3, 0, 2, present={0, 2})
    d, _ = distance_field(1, 3, 2, present={0, 2})
    assert np.isinf(d[0])
