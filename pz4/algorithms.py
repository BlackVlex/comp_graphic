import heapq
from collections import deque


def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def reconstruct(came_from, start, goal):
    if goal == start:
        return [start]
    if goal not in came_from:
        return []
    path = [goal]
    current = goal
    while current != start:
        if current not in came_from:
            return []
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def _path_cost(grid, path):
    return sum(grid.movement_cost(n) for n in path[1:])


def bfs_steps(grid, start, goal):
    queue = deque([start])
    visited = {start}
    came_from = {}
    visit_count = 0

    while queue:
        current = queue.popleft()
        visit_count += 1

        if current == goal:
            path = reconstruct(came_from, start, goal)
            yield {"type": "found", "path": path,
                   "visited": visit_count, "frontier": len(queue),
                   "cost": _path_cost(grid, path)}
            return

        if current != start:
            yield {"type": "visit", "node": current,
                   "visited": visit_count, "frontier": len(queue)}

        for nxt in grid.get_neighbors(current):
            if nxt in visited:
                continue
            visited.add(nxt)
            came_from[nxt] = current
            queue.append(nxt)
            yield {"type": "open", "node": nxt,
                   "visited": visit_count, "frontier": len(queue)}

    yield {"type": "not_found", "visited": visit_count}


def dijkstra_steps(grid, start, goal):
    frontier = [(0, start)]
    cost_so_far = {start: 0}
    came_from = {}
    closed = set()
    visit_count = 0

    while frontier:
        current_cost, current = heapq.heappop(frontier)
        if current in closed:
            continue
        closed.add(current)
        visit_count += 1

        if current == goal:
            path = reconstruct(came_from, start, goal)
            yield {"type": "found", "path": path,
                   "visited": visit_count, "frontier": len(frontier),
                   "cost": current_cost}
            return

        if current != start:
            yield {"type": "visit", "node": current,
                   "visited": visit_count, "frontier": len(frontier)}

        for nxt in grid.get_neighbors(current):
            new_cost = current_cost + grid.movement_cost(nxt)
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                came_from[nxt] = current
                heapq.heappush(frontier, (new_cost, nxt))
                if nxt not in closed:
                    yield {"type": "open", "node": nxt,
                           "visited": visit_count, "frontier": len(frontier)}

    yield {"type": "not_found", "visited": visit_count}


def a_star_steps(grid, start, goal):
    frontier = [(heuristic(start, goal), 0, start)]
    cost_so_far = {start: 0}
    came_from = {}
    closed = set()
    visit_count = 0

    while frontier:
        f, current_cost, current = heapq.heappop(frontier)
        if current in closed:
            continue
        closed.add(current)
        visit_count += 1

        if current == goal:
            path = reconstruct(came_from, start, goal)
            yield {"type": "found", "path": path,
                   "visited": visit_count, "frontier": len(frontier),
                   "cost": current_cost}
            return

        if current != start:
            yield {"type": "visit", "node": current,
                   "visited": visit_count, "frontier": len(frontier)}

        for nxt in grid.get_neighbors(current):
            new_cost = current_cost + grid.movement_cost(nxt)
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                priority = new_cost + heuristic(nxt, goal)
                came_from[nxt] = current
                heapq.heappush(frontier, (priority, new_cost, nxt))
                if nxt not in closed:
                    yield {"type": "open", "node": nxt,
                           "visited": visit_count, "frontier": len(frontier)}

    yield {"type": "not_found", "visited": visit_count}