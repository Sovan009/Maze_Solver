import pygame
import sys
from maze import EMPTY, WALL, WEIGHT, START, END

CELL = 36
PANEL_H = 160
FPS = 60

COLORS = {
    EMPTY:    (248, 250, 252),
    WALL:     ( 30,  41,  59),
    WEIGHT:   (167, 139, 250),
    START:    ( 34, 197,  94),
    END:      (249, 115,  22),
    'visited':(191, 219, 254),
    'frontier':(224,242,254),
    'path':   (253, 224, 132),
    'grid':   (203, 213, 225),
    'bg':     (241, 245, 249),
    'panel':  (255, 255, 255),
    'btn':    (226, 232, 240),
    'btn_act':(191, 219, 254),
    'text':   ( 30,  41,  59),
    'muted':  (100, 116, 139),
}

class Button:
    def __init__(self, x, y, w, h, label, tag=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label
        self.tag = tag or label
        self.active = False

    def draw(self, surf, font):
        color = COLORS['btn_act'] if self.active else COLORS['btn']
        pygame.draw.rect(surf, color, self.rect, border_radius=8)
        pygame.draw.rect(surf, COLORS['grid'], self.rect, 1, border_radius=8)
        txt = font.render(self.label, True, COLORS['text'])
        surf.blit(txt, txt.get_rect(center=self.rect.center))

    def hit(self, pos):
        return self.rect.collidepoint(pos)

class Visualizer:
    def __init__(self, maze):
        pygame.init()
        self.maze = maze
        self.W = maze.cols * CELL
        self.H = maze.rows * CELL + PANEL_H
        self.screen = pygame.display.set_mode((self.W, self.H))
        pygame.display.set_caption('Maze Solver')
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Segoe UI', 13)
        self.font_lg = pygame.font.SysFont('Segoe UI', 20, bold=True)
        self.font_sm = pygame.font.SysFont('Segoe UI', 11)

        self.visited = set()
        self.frontier = set()
        self.path = []
        self.tool = 'wall'
        self.algo = 'bfs'
        self.drawing = False
        self.speed = 3   # 1-5
        self.stats = {'visited': '—', 'path': '—', 'cost': '—', 'time': '—'}
        self.info = 'Draw walls, then press Solve.'
        self._build_buttons()

    def _build_buttons(self):
        y0 = self.maze.rows * CELL + 10
        self.algo_btns = [
            Button(10,  y0, 60, 30, 'DFS',   'dfs'),
            Button(76,  y0, 60, 30, 'BFS',   'bfs'),
            Button(142, y0, 60, 30, 'A*',    'astar'),
        ]
        self.algo_btns[1].active = True

        self.tool_btns = [
            Button(10,  y0+40, 60,  28, 'Wall',   'wall'),
            Button(76,  y0+40, 80,  28, 'Weight', 'weight'),
            Button(162, y0+40, 70,  28, 'Start',  'start'),
            Button(238, y0+40, 60,  28, 'End',    'end'),
            Button(304, y0+40, 60,  28, 'Erase',  'erase'),
        ]
        self.tool_btns[0].active = True

        rx = self.W - 220
        self.action_btns = [
            Button(rx,      y0,    80, 30, 'Solve',    'solve'),
            Button(rx+86,   y0,    90, 30, 'New maze', 'new'),
            Button(rx,      y0+38, 80, 30, 'Reset',    'reset'),
            Button(rx+86,   y0+38, 90, 30, 'Clear',    'clear'),
        ]

    def reset_path(self):
        from maze import VISITED_C, FRONTIER_C, PATH_C
        self.visited.clear(); self.frontier.clear(); self.path = []
        for r in range(self.maze.rows):
            for c in range(self.maze.cols):
                if self.maze.grid[r][c] not in (EMPTY, WALL, WEIGHT, START, END):
                    self.maze.grid[r][c] = EMPTY
        self.stats = {'visited':'—','path':'—','cost':'—','time':'—'}
        self.info = 'Path cleared.'

    def draw_grid(self):
        surf = self.screen
        mr = self.maze.rows * CELL
        pygame.draw.rect(surf, COLORS['bg'], (0, 0, self.W, mr))
        for r in range(self.maze.rows):
            for c in range(self.maze.cols):
                x, y = c*CELL, r*CELL
                cell = self.maze.grid[r][c]
                pos = (r, c)
                if pos in self.path and cell not in (START, END):
                    color = COLORS['path']
                elif pos in self.visited and cell not in (START, END):
                    color = COLORS['visited']
                elif pos in self.frontier and cell not in (START, END):
                    color = COLORS['frontier']
                else:
                    color = COLORS.get(cell, COLORS[EMPTY])
                pygame.draw.rect(surf, color, (x, y, CELL, CELL))
                pygame.draw.rect(surf, COLORS['grid'], (x, y, CELL, CELL), 1)
                if cell == START:
                    t = self.font.render('S', True, (255,255,255))
                    surf.blit(t, t.get_rect(center=(x+CELL//2, y+CELL//2)))
                elif cell == END:
                    t = self.font.render('E', True, (255,255,255))
                    surf.blit(t, t.get_rect(center=(x+CELL//2, y+CELL//2)))
                elif cell == WEIGHT:
                    t = self.font_sm.render('W', True, (109,40,217))
                    surf.blit(t, t.get_rect(center=(x+CELL//2, y+CELL//2)))

    def draw_panel(self):
        surf = self.screen
        py = self.maze.rows * CELL
        pygame.draw.rect(surf, COLORS['panel'], (0, py, self.W, PANEL_H))
        pygame.draw.line(surf, COLORS['grid'], (0, py), (self.W, py), 1)

        for b in self.algo_btns + self.tool_btns + self.action_btns:
            b.draw(surf, self.font)

        # Speed slider label
        spd_x = 10
        spd_y = py + 82
        t = self.font.render(f'Speed: {self.speed}/5', True, COLORS['muted'])
        surf.blit(t, (spd_x, spd_y))
        pygame.draw.rect(surf, COLORS['btn'], (spd_x, spd_y+18, 200, 8), border_radius=4)
        filled = int(200 * self.speed / 5)
        pygame.draw.rect(surf, COLORS['btn_act'], (spd_x, spd_y+18, filled, 8), border_radius=4)

        # Stats
        labels = [('Visited', self.stats['visited']), ('Path len', self.stats['path']),
                  ('Cost', self.stats['cost']), ('Time ms', self.stats['time'])]
        sx = self.W - 380
        for i,(lbl,val) in enumerate(labels):
            bx = sx + i*92
            pygame.draw.rect(surf, COLORS['bg'], (bx, py+75, 88, 52), border_radius=8)
            lt = self.font_sm.render(lbl, True, COLORS['muted'])
            surf.blit(lt, (bx+6, py+80))
            vt = self.font_lg.render(str(val), True, COLORS['text'])
            surf.blit(vt, (bx+6, py+96))

        # Info bar
        it = self.font.render(self.info, True, COLORS['muted'])
        surf.blit(it, (10, py + PANEL_H - 18))

    def get_cell(self, mx, my):
        if my >= self.maze.rows * CELL:
            return None
        return my // CELL, mx // CELL

    def handle_cell_click(self, mx, my):
        pos = self.get_cell(mx, my)
        if not pos:
            return
        r, c = pos
        if not (0 <= r < self.maze.rows and 0 <= c < self.maze.cols):
            return
        cur = self.maze.grid[r][c]
        if self.tool == 'wall' and cur in (EMPTY, WEIGHT):
            self.maze.grid[r][c] = WALL
        elif self.tool == 'weight' and cur == EMPTY:
            self.maze.grid[r][c] = WEIGHT
        elif self.tool == 'erase' and cur not in (START, END):
            self.maze.grid[r][c] = EMPTY
        elif self.tool == 'start' and cur not in (WALL, END):
            self.maze.grid[self.maze.start[0]][self.maze.start[1]] = EMPTY
            self.maze.start = (r, c)
            self.maze.grid[r][c] = START
        elif self.tool == 'end' and cur not in (WALL, START):
            self.maze.grid[self.maze.end[0]][self.maze.end[1]] = EMPTY
            self.maze.end = (r, c)
            self.maze.grid[r][c] = END

    def run_solve(self):
        import time
        from algorithms import bfs, dfs, astar, build_path
        self.visited.clear(); self.frontier.clear(); self.path = []
        self.info = f'Running {self.algo.upper()}...'
        t0 = time.perf_counter()
        fn = {'bfs': bfs, 'dfs': dfs, 'astar': astar}[self.algo]
        frames, parent, found = fn(self.maze)
        t1 = time.perf_counter()
        delay_map = {1:80, 2:30, 3:12, 4:4, 5:0}
        delay = delay_map[self.speed]
        vc = 0
        for ftype, fr, fc in frames:
            if ftype == 'visit':
                self.visited.add((fr, fc)); vc += 1
            else:
                self.frontier.add((fr, fc))
            self.draw_grid(); self.draw_panel()
            pygame.display.flip()
            if delay > 0:
                pygame.time.wait(delay)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
        if found:
            self.path = set(build_path(parent, self.maze.end))
            cost = sum(self.maze.cell_cost(r,c) for r,c in self.path
                       if (r,c) not in (self.maze.start, self.maze.end))
            self.stats = {
                'visited': vc,
                'path': len(self.path)-2,
                'cost': cost,
                'time': round((t1-t0)*1000)
            }
            self.info = f'{self.algo.upper()} found a path! {len(self.path)-2} steps, cost {cost}.'
        else:
            self.info = f'{self.algo.upper()}: no path found.'
            self.stats['visited'] = vc

    def run(self):
        self.maze.generate_random()
        running = True
        while running:
            self.clock.tick(FPS)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = e.pos
                    self.drawing = True
                    for b in self.algo_btns:
                        if b.hit((mx,my)):
                            [x.__setattr__('active',False) for x in self.algo_btns]
                            b.active = True; self.algo = b.tag
                    for b in self.tool_btns:
                        if b.hit((mx,my)):
                            [x.__setattr__('active',False) for x in self.tool_btns]
                            b.active = True; self.tool = b.tag
                    for b in self.action_btns:
                        if b.hit((mx,my)):
                            if b.tag == 'solve':   self.run_solve()
                            elif b.tag == 'new':   self.maze.generate_random(); self.visited.clear(); self.frontier.clear(); self.path=[]; self.stats={'visited':'—','path':'—','cost':'—','time':'—'}
                            elif b.tag == 'reset': self.visited.clear(); self.frontier.clear(); self.path=[]
                            elif b.tag == 'clear': self.maze.__init__(); self.visited.clear(); self.frontier.clear(); self.path=[]
                    # speed click
                    py = self.maze.rows * CELL
                    spd_rect = pygame.Rect(10, py+100, 200, 16)
                    if spd_rect.collidepoint(mx, my):
                        self.speed = max(1, min(5, round((mx-10)/40)+1))
                    self.handle_cell_click(mx, my)
                elif e.type == pygame.MOUSEBUTTONUP:
                    self.drawing = False
                elif e.type == pygame.MOUSEMOTION and self.drawing:
                    self.handle_cell_click(*e.pos)
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_RETURN: self.run_solve()
                    elif e.key == pygame.K_r: self.visited.clear(); self.frontier.clear(); self.path=[]
                    elif e.key == pygame.K_n: self.maze.generate_random()

            self.draw_grid()
            self.draw_panel()
            pygame.display.flip()
        pygame.quit()