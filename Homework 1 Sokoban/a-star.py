from collections import defaultdict, deque
import copy

# Priority Queue for the open list
class PQ:
    def __init__(self):
        self.data = [None] * 5001
        self.data[4999] = 0
        self.data[5000] = 100000

    def add(self, my_path, new_cost):
        self.data[4999] += 1
        self.data[5000] = min(self.data[5000], new_cost)
        if not self.data[new_cost]:
            self.data[new_cost] = []
        self.data[new_cost].append(my_path)

    def lowest_cost(self, start):
        if self.data[4999] == 0:
            return 100000
        else:
            i = start
            while not self.data[i]:
                i += 1
            return i

    def remove(self):
        old_cost = self.data[5000]
        if self.data[4999] == 0:
            return None
        ans = self.data[old_cost].pop(0)
        self.data[4999] -= 1
        self.data[5000] = self.lowest_cost(old_cost)
        return ans

    def peek(self):
        old_cost = self.data[5000]
        return None if self.data[4999] == 0 else self.data[old_cost][0]

    def empty(self):
        return self.data[4999] == 0

# Hash table for the closed list
class MyHT:
    def __init__(self, size):
        self.size = size
        self.data = defaultdict(list)

    def hash_fn(self, s):
        def hash_helper(start, l):
            return start if not l else hash_helper(l[0] + start * 65559, l[1:])
        
        ans = 0
        for item in s:
            ans = hash_helper(ans, item)
        return ans

    def remove(self, key):
        hash_val = self.hash_fn(key) % self.size
        self.data[hash_val] = [kv for kv in self.data[hash_val] if kv[0] != key]

    def add(self, key, value):
        hash_val = self.hash_fn(key) % self.size
        self.data[hash_val].append((key, value))

    def get(self, key):
        hash_val = self.hash_fn(key) % self.size
        for k, v in self.data[hash_val]:
            if k == key:
                return v
        return None

# A* implementation
class MyPath:
    def __init__(self, state, previous=None, cost_so_far=0, total_cost=0):
        self.state = state
        self.previous = previous
        self.cost_so_far = cost_so_far
        self.total_cost = total_cost

    def states(self):
        if not self:
            return []
        return [self.state] + MyPath.states(self.previous)

expanded = 0
generated = 1

def astar(start_state, goal_p, successors, cost_fn, remaining_cost_fn):
    global expanded, generated
    expanded, generated = 0, 1
    open_list = PQ()
    closed_list = MyHT(1000000)
    open_list.add(MyPath(start_state), 0)
    while not open_list.empty():
        if goal_p(open_list.peek().state):
            return list(reversed(MyPath.states(open_list.peek())))
        my_path = open_list.remove()
        state = my_path.state
        new_val = my_path.total_cost
        hash_val = closed_list.hash_fn(state)
        closed_val = closed_list.get(state)
        if not closed_val or new_val < closed_val:
            expanded += 1
            if closed_val:
                closed_list.remove(state)
            closed_list.add(state, new_val)
            for state2 in successors(state):
                cost = my_path.cost_so_far + cost_fn(state, state2)
                cost2 = remaining_cost_fn(state2)
                total_cost = cost + cost2
                generated += 1
                open_list.add(MyPath(state2, my_path, cost, total_cost), total_cost)

# The rest of the code for testing and other purposes would go here

# Game State Representation
BLANK = 0
WALL = 1
BOX = 2
KEEPER = 3
GOAL = 4
BOX_ON_GOAL = 5
KEEPER_ON_GOAL = 6

# Directions
DIRECTIONS = {
    'UP': (-1, 0),
    'DOWN': (1, 0),
    'LEFT': (0, -1),
    'RIGHT': (0, 1)
}

# Takes a state as the argument and returns true IFF the state is a goal state of the game
def goal_test(state):
    return all(cell != BOX for row in state for cell in row)

# Takes in a State S, a row number r, and a column number c
# Return the integer content of state S at square (r, c)
# If the square is outside the scope of the problem, return the value of a wall
def get_square(state, r, c):
    if 0 <= r < len(state) and 0 <= c < len(state[0]):
        return state[r][c]
    return WALL

# Takes in a state S, a row number r, a column number c, and a square content v (integer)
# Return a new State S' that is obtained by setting the square (r, c) to value v
def set_square(state, r, c, value):
    new_state = copy.deepcopy(state)
    new_state[r][c] = value
    return new_state

# Keep track of the state of the keeper
# Return the position of the keeper
def find_keeper(state):
    for r, row in enumerate(state):
        for c, cell in enumerate(row):
            if cell in (KEEPER, KEEPER_ON_GOAL):
                return r, c

# Takes in a state S and a move direction D
# Return the state that is the result of moving the keeper in state S in direction D
# NIL should be returned if the move is invalid (e.g. there is a wall in that direction)
def try_move(state, direction):
    r, c = find_keeper(state)
    dr, dc = DIRECTIONS[direction]
    nr, nc = r + dr, c + dc
    if get_square(state, nr, nc) in (BLANK, GOAL):
        new_state = set_square(state, r, c, GOAL if state[r][c] == KEEPER_ON_GOAL else BLANK)
        new_state = set_square(new_state, nr, nc, KEEPER_ON_GOAL if get_square(state, nr, nc) == GOAL else KEEPER)
        return new_state
    elif get_square(state, nr, nc) in (BOX, BOX_ON_GOAL):
        nnr, nnc = nr + dr, nc + dc
        if get_square(state, nnr, nnc) in (BLANK, GOAL):
            new_state = set_square(state, r, c, GOAL if state[r][c] == KEEPER_ON_GOAL else BLANK)
            new_state = set_square(new_state, nr, nc, KEEPER_ON_GOAL if get_square(state, nr, nc) == GOAL else KEEPER)
            new_state = set_square(new_state, nnr, nnc, BOX_ON_GOAL if get_square(state, nnr, nnc) == GOAL else BOX)
            return new_state
    return None

# Takes a state as the argument and returns the list of all states that can be reached from the given state in one move
def next_states(state):
    return [s for d in DIRECTIONS if (s := try_move(state, d)) is not None]

# Returns the constant 0. This is a trivial admissible heuristic
def h0(state):
    return 0

# Returns the number of boxes which are not on goal positions in the given state
# This heuristic is admissible because it counts each box that needs to be moved to a goal,
# and because the box needs to be moved to a goal, the heuristic will never overestimate the cost.
def h1(state):
    return sum(1 for row in state for cell in row if cell == BOX)

# Heuristic to make the A* search engine perform better
# This heuristic function takes in a state and returns an integer (>=0).
# Manhattan distance will be used as heuristic between box and goal state
def h403138109(state):
    keeper_r, keeper_c = find_keeper(state)
    box_positions = [(r, c) for r, row in enumerate(state) for c, cell in enumerate(row) if cell == BOX]
    return sum(abs(keeper_r - r) + abs(keeper_c - c) for r, c in box_positions)

# Print out each state using the given game state representations
def print_state(state):
    mapping = {BLANK: ' ', WALL: '#', BOX: '$', KEEPER: '@', GOAL: '.', BOX_ON_GOAL: '*', KEEPER_ON_GOAL: '+'}
    for row in state:
        print(''.join(mapping[cell] for cell in row))
    print()

# Test cases
'''
# Test case Figure 1
test_state = [
    [0, 0, 1, 1, 1, 1, 0, 0, 0],
    [1, 1, 1, 0, 0, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 2, 0, 1],
    [1, 0, 1, 0, 0, 1, 2, 0, 1],
    [1, 0, 4, 0, 4, 1, 3, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1]
]
'''
test_state = [
    [0, 0, 1, 1, 1, 1, 1, 0],
    [1, 1, 1, 0, 0, 0, 1, 0],
    [1, 0, 2, 0, 1, 0, 1, 1],
    [1, 0, 1, 0, 0, 4, 0, 1],
    [1, 0, 0, 0, 0, 1, 0, 1],
    [1, 1, 0, 1, 0, 0, 0, 1],
    [0, 1, 3, 0, 0, 1, 1, 1],
    [0, 1, 1, 1, 1, 1, 0, 0]
]
'''
# Another test case
test_state = [
    [0, 0, 1, 1, 1, 0, 0, 0],
    [0, 0, 1, 4, 1, 0, 0, 0],
    [0, 0, 1, 0, 1, 1, 1, 1],
    [1, 1, 1, 2, 0, 2, 4, 1],
    [1, 4, 0, 2, 3, 1, 1, 1],
    [1, 1, 1, 1, 2, 1, 0, 0],
    [0, 0, 0, 1, 4, 1, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 0]
]

# Test case impossible solution
test_state = [
    [0, 1, 1, 1, 0],
    [1, 2, 3, 4, 1],
    [0, 1, 1, 1, 0]
]
'''
# Solve the test case
solution = astar(test_state, goal_test, next_states, lambda cost, remaining_cost: 1, h403138109)
if solution:
    for s in solution:
        print_state(s)
    print(f"Total moves: {len(solution) - 1}")
else:
    print("No solution found.")