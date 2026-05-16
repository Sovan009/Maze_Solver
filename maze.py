import random

EMPTY, WALL, WEIGHT, START, END = 0, 1, 2, 3, 4

class Maze:
    def __init__(self, rows=18, cols=28):
        self.rows = rows
        self.cols = cols
        self.grid = [[EMPTY]*cols for _ in range(rows)]
        self.start = (2, 2)
        self.end = (rows-3, cols-3)
        self.grid[self.start[0]][self.start[1]] = START
        self.grid[self.end[0]][self.end[1]] = END

    def generate_random(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) in (self.start, self.end):
                    continue
                x = random.random()
                if x < 0.28:
                    self.grid[r][c] = WALL
                elif x < 0.38:
                    self.grid[r][c] = WEIGHT
                else:
                    self.grid[r][c] = EMPTY
        self._clear_around(self.start)
        self._clear_around(self.end)
        self.grid[self.start[0]][self.start[1]] = START
        self.grid[self.end[0]][self.end[1]] = END

    def _clear_around(self, pos):
        r, c = pos
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if (nr, nc) not in (self.start, self.end):
                        self.grid[nr][nc] = EMPTY

    def neighbors(self, r, c):
        result = []
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                if self.grid[nr][nc] != WALL:
                    result.append((nr, nc))
        return result

    def cell_cost(self, r, c):
        return 3 if self.grid[r][c] == WEIGHT else 1