from collections import deque
import heapq

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def reconstruct_path(came_from, current):
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path

def bfs_steps(grid, start, goal):
    queue = deque([start])
    came_from = {start: None}
    visited = {start}
    
    while queue:
        current = queue.popleft()
        grid.mark_closed(current)
        yield {"visited": 1}
        
        if current == goal:
            path = reconstruct_path(came_from, current)
            grid.mark_path(path)
            yield {"found": True, "path_len": len(path), "cost": len(path)-1}
            return
            
        for nxt in grid.get_neighbors(current):
            if nxt not in visited:
                visited.add(nxt)
                came_from[nxt] = current
                grid.mark_open(nxt)
                queue.append(nxt)
                yield {"discovered": 1}
                
    yield {"found": False}

def dijkstra_steps(grid, start, goal):
    frontier = [(0, 0, start)] # (cost, count, node)
    came_from = {start: None}
    cost_so_far = {start: 0}
    count = 1
    
    while frontier:
        current_cost, _, current = heapq.heappop(frontier)
        grid.mark_closed(current)
        yield {"visited": 1}
        
        if current == goal:
            path = reconstruct_path(came_from, current)
            grid.mark_path(path)
            yield {"found": True, "path_len": len(path), "cost": cost_so_far[goal]}
            return
            
        for nxt in grid.get_neighbors(current):
            new_cost = cost_so_far[current] + grid.get_cost(nxt)
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                came_from[nxt] = current
                grid.mark_open(nxt)
                heapq.heappush(frontier, (new_cost, count, nxt))
                count += 1
                yield {"discovered": 1}
                
    yield {"found": False}

def astar_steps(grid, start, goal):
    frontier = [(0, 0, start)] # (priority, count, node)
    came_from = {start: None}
    cost_so_far = {start: 0}
    count = 1
    
    while frontier:
        _, _, current = heapq.heappop(frontier)
        grid.mark_closed(current)
        yield {"visited": 1}
        
        if current == goal:
            path = reconstruct_path(came_from, current)
            grid.mark_path(path)
            yield {"found": True, "path_len": len(path), "cost": cost_so_far[goal]}
            return
            
        for nxt in grid.get_neighbors(current):
            new_cost = cost_so_far[current] + grid.get_cost(nxt)
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                priority = new_cost + heuristic(nxt, goal)
                came_from[nxt] = current
                grid.mark_open(nxt)
                heapq.heappush(frontier, (priority, count, nxt))
                count += 1
                yield {"discovered": 1}
                
    yield {"found": False}