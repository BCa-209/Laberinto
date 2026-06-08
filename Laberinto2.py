import sys
import heapq


class Node():
    def __init__(self, state, parent, action, cost=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.cost = cost


# ---------------- FRONTIERS ----------------

class StackFrontier():
    def __init__(self):
        self.frontier = []

    def add(self, node):
        self.frontier.append(node)

    def contains_state(self, state):
        return any(node.state == state for node in self.frontier)

    def empty(self):
        return len(self.frontier) == 0

    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        return self.frontier.pop()


class QueueFrontier(StackFrontier):
    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        node = self.frontier[0]
        self.frontier = self.frontier[1:]
        return node


class PriorityFrontier():
    def __init__(self):
        self.frontier = []
        self.count = 0

    def add(self, node, priority):
        heapq.heappush(self.frontier, (priority, self.count, node))
        self.count += 1

    def empty(self):
        return len(self.frontier) == 0

    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        return heapq.heappop(self.frontier)[2]


# ---------------- MAZE ----------------

class Maze():

    def __init__(self, filename):

        with open(filename) as f:
            contents = f.read()

        if contents.count("A") != 1:
            raise Exception("maze must have exactly one start point")
        if contents.count("B") != 1:
            raise Exception("maze must have exactly one goal")

        contents = contents.splitlines()
        self.height = len(contents)
        self.width = max(len(line) for line in contents)

        self.walls = []
        for i in range(self.height):
            row = []
            for j in range(self.width):
                try:
                    if contents[i][j] == "A":
                        self.start = (i, j)
                        row.append(False)
                    elif contents[i][j] == "B":
                        self.goal = (i, j)
                        row.append(False)
                    elif contents[i][j] == " ":
                        row.append(False)
                    else:
                        row.append(True)
                except IndexError:
                    row.append(False)
            self.walls.append(row)

        self.solution = None

    # ----------- HEURISTIC -----------

    def heuristic(self, state):
        row, col = state
        goal_row, goal_col = self.goal
        return abs(row - goal_row) + abs(col - goal_col)

    # ----------- PRINT -----------

    def print(self):
        solution = self.solution[1] if self.solution else None
        print()
        for i, row in enumerate(self.walls):
            for j, col in enumerate(row):
                if col:
                    print("█", end="")
                elif (i, j) == self.start:
                    print("A", end="")
                elif (i, j) == self.goal:
                    print("B", end="")
                elif solution and (i, j) in solution:
                    print("*", end="")
                else:
                    print(" ", end="")
            print()
        print()

    # ----------- NEIGHBORS -----------

    def neighbors(self, state):
        row, col = state
        candidates = [
            ("up", (row - 1, col)),
            ("down", (row + 1, col)),
            ("left", (row, col - 1)),
            ("right", (row, col + 1))
        ]

        result = []
        for action, (r, c) in candidates:
            if 0 <= r < self.height and 0 <= c < self.width and not self.walls[r][c]:
                result.append((action, (r, c)))
        return result

    # ----------- RECONSTRUCT -----------

    def reconstruct(self, node):
        actions = []
        cells = []

        while node.parent is not None:
            actions.append(node.action)
            cells.append(node.state)
            node = node.parent

        actions.reverse()
        cells.reverse()
        self.solution = (actions, cells)

    # ----------- SOLVERS -----------

    def solve(self, method="bfs"):

        self.num_explored = 0
        self.explored = set()

        if method == "dfs":
            frontier = StackFrontier()
            start = Node(self.start, None, None)
            frontier.add(start)

        elif method == "bfs":
            frontier = QueueFrontier()
            start = Node(self.start, None, None)
            frontier.add(start)

        elif method == "greedy":
            frontier = PriorityFrontier()
            start = Node(self.start, None, None)
            frontier.add(start, self.heuristic(self.start))

        elif method == "astar":
            frontier = PriorityFrontier()
            start = Node(self.start, None, None, cost=0)
            frontier.add(start, self.heuristic(self.start))
            cost_so_far = {self.start: 0}

        else:
            raise Exception("Unknown method")

        while True:

            if frontier.empty():
                raise Exception("no solution")

            node = frontier.remove()
            self.num_explored += 1

            if node.state == self.goal:
                self.reconstruct(node)
                return

            self.explored.add(node.state)

            for action, state in self.neighbors(node.state):

                if method in ["dfs", "bfs"]:
                    if not frontier.contains_state(state) and state not in self.explored:
                        child = Node(state, node, action)
                        frontier.add(child)

                elif method == "greedy":
                    if state not in self.explored:
                        child = Node(state, node, action)
                        priority = self.heuristic(state)
                        frontier.add(child, priority)

                elif method == "astar":
                    new_cost = node.cost + 1

                    if state not in cost_so_far or new_cost < cost_so_far[state]:
                        cost_so_far[state] = new_cost
                        priority = new_cost + self.heuristic(state)
                        child = Node(state, node, action, new_cost)
                        frontier.add(child, priority)


# ---------------- MAIN ----------------

if len(sys.argv) not in [2, 3]:
    sys.exit("Usage: python maze.py maze.txt [bfs|dfs|greedy|astar]")

filename = sys.argv[1]
method = sys.argv[2] if len(sys.argv) == 3 else "bfs"

m = Maze(filename)

print("Maze:")
m.print()

print(f"Solving using {method.upper()}...")
m.solve(method)

print("States Explored:", m.num_explored)
print("Solution:")
m.print()
m.output_image(f"maze-{method}.png", show_solution=True, show_explored=True)