from maze import Maze
from visualizer import Visualizer

if __name__ == '__main__':
    maze = Maze(rows=18, cols=28)
    viz = Visualizer(maze)
    viz.run()