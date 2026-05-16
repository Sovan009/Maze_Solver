from collections import deque
import heapq

def bfs(maze):
    start, end = maze.start, maze.end
    visited = {start}
    parent = {start: None}
    queue = deque([start])
    frames = []

    while queue:
        r, c = queue.popleft()
        frames.append(('visit', r, c))
        if (r, c) == end:
            return frames, parent, True
        for nr, nc in maze.neighbors(r, c):
            if (nr, nc) not in visited:
                visited.add((nr, nc))
                parent[(nr, nc)] = (r, c)
                queue.append((nr, nc))
                frames.append(('frontier', nr, nc))
    return frames, parent, False

def dfs(maze):
    start, end = maze.start, maze.end
    visited = {start}
    parent = {start: None}
    stack = [start]
    frames = []

    while stack:
        r, c = stack.pop()
        frames.append(('visit', r, c))
        if (r, c) == end:
            return frames, parent, True
        for nr, nc in maze.neighbors(r, c):
            if (nr, nc) not in visited:
                visited.add((nr, nc))
                parent[(nr, nc)] = (r, c)
                stack.append((nr, nc))
    return frames, parent, False

def astar(maze):
    start, end = maze.start, maze.end
    dist = {start: 0}
    parent = {start: None}
    frames = []

    def h(r, c):
        return abs(r - end[0]) + abs(c - end[1])

    pq = [(h(*start), 0, start)]

    while pq:
        _, cost, (r, c) = heapq.heappop(pq)
        if cost > dist.get((r, c), float('inf')):
            continue
        frames.append(('visit', r, c))
        if (r, c) == end:
            return frames, parent, True
        for nr, nc in maze.neighbors(r, c):
            new_cost = cost + maze.cell_cost(nr, nc)
            if new_cost < dist.get((nr, nc), float('inf')):
                dist[(nr, nc)] = new_cost
                parent[(nr, nc)] = (r, c)
                heapq.heappush(pq, (new_cost + h(nr, nc), new_cost, (nr, nc)))
                frames.append(('frontier', nr, nc))
    return frames, parent, False

def build_path(parent, end):
    path = []
    cur = end
    while cur is not None:
        path.append(cur)
        cur = parent.get(cur)
    return list(reversed(path))