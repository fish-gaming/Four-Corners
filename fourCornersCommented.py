import time
import heapq
from collections import deque
from problemGraphics import pacmanGraphic

# ------------------------------
# State Representation
# ------------------------------
class State:
    def __init__(self, position, corners_visited):
        """
        position: (x, y) tuple for Pacman's location
        corners_visited: tuple of booleans (length 4), True if corner pellet eaten
        """
        self.position = position
        self.corners_visited = corners_visited

    def is_goal(self):
        return all(self.corners_visited)

    def __eq__(self, other):
        return (self.position == other.position and
                self.corners_visited == other.corners_visited)

    def __hash__(self):
        return hash((self.position, self.corners_visited))

# ------------------------------
# Problem Definition
# ------------------------------
class PacmanProblem:
    def __init__(self, mazeFile):
        self.xStep = 40
        self.yStep = 40
        
        self.readMaze(mazeFile)
        self.start = self.pacman
        self.corners = [(1, 1), (1, self.yMax - 1),
                        (self.xMax - 1, 1), (self.xMax - 1, self.yMax - 1)]

    def readMaze (self, mazeFile):
        self.walls = []
        self.pacman = 0
        self.food = []
        self.xMax = 0
        self.yMax = 0
        
        f = open (mazeFile, 'r')
        if f:
            y = 0
            while True:
                s = list (f.readline ())
                #print (s)
                
                if s == []: break
                if s[-1] == '\n': s.pop()
                x=0
                for k in s:
                    if k == '*': self.walls.append ((x, y))
                    if k == 'P': self.pacman = (x, y)
                    if k == '.': self.food.append ((x, y))
                    x += 1
                y += 1
                self.xMax = max (self.xMax, x-1)
            self.yMax = y-1
            #print(self.walls)
            return True
        else:
            print ('File not found')
        return False
    
    def get_start_state(self):
        visited = tuple([False, False, False, False])
        return State(self.start, visited)

    def get_successors(self, state):
        """Return list of (next_state, action, cost)."""
        successors = []
        x, y = state.position
        moves = [("L", (x - 1, y)),
                 ("R", (x + 1, y)),
                 ("U", (x, y - 1)),
                 ("D", (x, y + 1))]

        for action, (nx, ny) in moves:
            if not (0 <= nx <= self.xMax and 0 <= ny <= self.yMax):
                continue
            if (nx, ny) in self.walls:
                continue
            visited = list(state.corners_visited)
            if (nx, ny) in self.corners:
                idx = self.corners.index((nx, ny))
                visited[idx] = True
            next_state = State((nx, ny), tuple(visited))
            successors.append((next_state, action, 1)) 
        return successors


def construct_path(e, visited):
    s, p, a = e
    path = [a]
    while p:
        p, a = visited[p]
        if p: path = [a] + path
    return path
# ------------------------------
# Search Algorithms (Skeletons + Hints)
# ------------------------------

def breadth_first_search(problem):
    """
    Pseudocode hint:
    - Create a queue (FIFO) and add the start state.
    - Keep track of visited states.
    - For each state:
        * If it's a goal, return the path of actions.
        * Otherwise expand successors and push them into the queue.
    - Use a dictionary to remember how you reached each state.
    """
    
    # BFS expands nodes in increasing order of path length and produces a shortest-path solution in steps
    start = problem.get_start_state()
    # TODO: Implement BFS
    frontier = [(start, None, None)] # frontier holds tuples of (state, parent, action)
    visited = {} # track expanded states
    
    while frontier:
        state, parent, action = frontier.pop(0)
        
        if state in visited: # ignore known states
            continue
    
        visited[state] = (parent, action) # remember how we go to this state
        
        if state.is_goal(): # know when we are done
            plan = construct_path((state, parent, action), visited)
            return plan, len(visited)
        
        
        for next_state, next_action, cost in problem.get_successors(state): # add legal successors
            if next_state not in visited:
                frontier.append((next_state, state, next_action))
    
    return [], len(visited)


def uniform_cost_search(problem):
    """
    Pseudocode hint:
    - Create a priority queue with (cost, state).
    - Keep track of visited states with their best cost so far.
    - Pop the lowest-cost state.
        * If it's a goal, return the path.
        * Otherwise expand successors.
        * If successor has a cheaper path, push it into the priority queue.
    """
    start = problem.get_start_state()
    # TODO: Implement UCS
    
    
    # UCS expands nodes based on the lowest cumulative path cost from the start node to the current node
    priorityQueue = []
    heapq.heappush(priorityQueue, (0, start, None, None)) # priority queue contains tuples for (path, state, parent, action)
    visited = {}
    cost_so_far = {start: 0}
    
    while priorityQueue:
        cost, state, parent, action = heapq.heappop(priorityQueue)

        if state in visited:
            continue

        visited[state] = (parent, action)
        
        if state.is_goal():
            plan = construct_path((state, parent, action), visited)
            return plan, cost, len(visited)


        for next_state, next_action, step_cost in problem.get_successors(state): # evaluate neighbors
            new_cost = cost + step_cost
            if next_state not in cost_so_far or new_cost < cost_so_far[next_state]: # only push this path if it is cheaper than any previous path
                cost_so_far[next_state] = new_cost
                heapq.heappush(priorityQueue,
                               (new_cost, next_state, state, next_action))
        
    return [], 0, len(visited)
    

def a_star_search(problem, heuristic):
    """
    Pseudocode hint:
    - Create a priority queue with (cost + heuristic, state).
    - Keep track of visited states with their best cost so far.
    - Pop the lowest f = g + h value.
        * If it's a goal, return the path.
        * Otherwise expand successors.
        * If successor has a cheaper path, update and push with new f.
    """
    
        # A* uses: f(n) = g(n) + h(n). g(n): path cost from start to state n. h(n): heuristic estimate of remaining cost
        # A* finds optimal solutions *if* h(n) is admissible

    start = problem.get_start_state()
    # TODO: Implement A*
    h_start = heuristic(start, problem)
    
    priorityQueue = []
    heapq.heappush(priorityQueue, (h_start, 0, start, None, None)) # # priority queue contains tuples for (f, g, state, parent, action)
    visited = {}    
    cost_so_far = {start: 0}
    
    while priorityQueue:
        f, g, state, parent, action = heapq.heappop(priorityQueue)
        
        if state in visited:
            continue

        visited[state] = (parent, action)
        
        if state.is_goal():
            plan = construct_path((state, parent, action), visited)
            return plan, g, len(visited)
        
        for next_state, next_action, step_cost in problem.get_successors(state): # explore successors
            new_g = g + step_cost
            if new_g >= cost_so_far.get(next_state, float('inf')): # keep cheaper paths
                    continue
                
            cost_so_far[next_state] = new_g
            h = heuristic(next_state, problem)
            new_f = new_g + h
            heapq.heappush(priorityQueue,
                           (new_f, new_g, next_state, state, next_action))
    
    return [], 0, len(visited)

# ------------------------------
# Heuristic Function
# ------------------------------
def manhattan_heuristic(state, problem):
    """Return Manhattan distance from Pacman to the farthest unvisited corner."""
    # A* with Manhattan distance is better because BFS and UCS are an uninformed search and are blind
    # A* with Manhattan distance is an informed search using a heuristic that guides it towards the goal
    
    x, y = state.position
    total = 0
    for i, (cx, cy) in enumerate(problem.corners):
        if not state.corners_visited[i]:
            total += abs(x - cx) + abs(y - cy)
    return total

# ------------------------------
# Main (Testing)
# ------------------------------
if __name__ == "__main__":
    problem = PacmanProblem('tinyCorners.txt')

    print("Running BFS...")
    plan, c = breadth_first_search(problem)
    print("BFS Path:", plan, 'no. of states=', c)
    pac = pacmanGraphic(400, 500, 0, 0, 'BFS')
    pac.setup(problem)
    pac.runPlan(problem, plan)

    problem = PacmanProblem('tinyCorners.txt')

    print("\nRunning UCS...")
    plan, cost, c = uniform_cost_search(problem)
    print("UCS Path:", plan, ' cost=', cost, 'no. of states=', c)
    pac = pacmanGraphic(400, 500, 400, 0, 'UCS')
    pac.setup(problem)
    pac.runPlan(problem, plan)

    problem = PacmanProblem('tinyCorners.txt')

    print("\nRunning A*...")
    plan, cost, c = a_star_search(problem, manhattan_heuristic)
    print("A* Path:", plan, 'cost=', cost, 'no, of states=', c)
    pac = pacmanGraphic(400, 500, 800, 0, 'A*')
    pac.setup(problem)
    pac.runPlan(problem, plan)
