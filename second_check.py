"""Second check for the paper "Partitioning transitive tournaments of odd order into three shifted copies of a digraph".

Usage: python3 second_check.py    (Python 3.8 or later, no packages, the file order.json in the same folder)
The last line has to be CONFIRMED.

No code is shared with verify.py, and the words S and w are not used. From order.json the program takes only the list of 141
vertices, the 70 digits that say in which part the edges {0, t} lie, and the 14 edges of the table.
  - Step 1 works with a table of all pairs of vertices: which one comes first, and in which part the edge lies.
  - Step 2 forgets the parts and finds them again from the order.
  - Step 3 makes the orders for n = 147, 153, ... from the order for n = 141 by putting in six vertices at a time.
  - Step 4 follows the proof: it looks at every gap between two places of the order and at the steps that pass over it.
  - Step 5 goes through all orders for n = 6, 9, 12, 15.
"""
import json
import pathlib
import sys

data = json.loads((pathlib.Path(__file__).resolve().parent / "order.json").read_text(encoding="ascii"))["example_141"]


def stop(text):
    print("ERROR:", text)
    sys.exit(1)


# ---------------------------------------------------------------- Step 1

def step_1(order, digits):
    n = len(order)
    if n % 2 == 0 or n % 3 or set(order) != set(range(n)):
        stop("the list is not an order of an odd multiple of 3 vertices")
    # after[u]: a number whose bit v is 1 if v comes after u
    after, mask = [0] * n, 0
    for u in reversed(order):
        after[u] = mask
        mask |= 1 << u
    # part[u][v]: walk with the shift from the edge {0, t}, once around; the part goes up by one with every step
    part = [[None] * n for _ in range(n)]
    for t in range(1, n // 2 + 1):
        u, v, j = 0, t, digits[t - 1]
        for _ in range(n):
            if part[u][v] is not None:
                stop("an edge is met twice")
            part[u][v] = part[v][u] = j
            u, v, j = (u + 1) % n, (v + 1) % n, (j + 1) % 3
        if (u, v, j) != (0, t, digits[t - 1]):
            stop("the walk around the cycle does not close")
    sizes = [0, 0, 0]
    turned = 0
    for u in range(n):
        for v in range(n):
            if u == v:
                continue
            if part[u][v] is None:
                stop("an edge without a part")
            sizes[part[u][v]] += 1
            now, then = after[u] >> v & 1, after[(u + 1) % n] >> ((v + 1) % n) & 1
            if now != then:
                turned += 1
                if part[u][v] != 2:
                    stop("the shift reverses the edge {%d, %d}, which lies in part %d" % (u, v, part[u][v]))
    # transitive: if v comes after u, then everything after v comes after u
    for u in range(n):
        for v in range(n):
            if after[u] >> v & 1 and after[v] & ~after[u]:
                stop("not transitive")
    return [s // 2 for s in sizes], turned // 2


# ---------------------------------------------------------------- Step 2

def step_2(order):
    n = len(order)
    place = [order.index(x) for x in range(n)]
    digits = []
    for t in range(1, n // 2 + 1):
        before = [place[x] < place[(x + t) % n] for x in range(n)]
        classes = {x % 3 for x in range(n) if before[x] != before[(x + 1) % n]}
        if len(classes) != 1:
            return None
        digits.append((2 - classes.pop()) % 3)       # these edges have to lie in part 2
    return digits


# ---------------------------------------------------------------- Step 3

def six_more(order, digits):
    """From n = 141 + 6i to n + 6: three vertices after 19 and three vertices before 104 + 6i on the cycle."""
    n = len(order)
    i = (n - 141) // 6
    border = 104 + 6 * i
    p = order.index(33 + 3 * i)
    new_name = [x if x < 20 else x + 3 if x < border else x + 6 for x in order]
    longer = (new_name[:36] + [20, 21, 22] + new_name[36:p + 1] + [border + 5, border + 4, border + 3] + new_name[p + 1:])
    return longer, digits[:36] + [digits[35]] * 3 + digits[36:]


# ---------------------------------------------------------------- Step 4

def step_4(order, digits):
    n = len(order)
    half = n // 2
    place = {x: p for p, x in enumerate(order)}
    opposite, parallel = set(), set()
    low = [min(place[x], place[(x + 1) % n]) for x in range(n)]
    high = [max(place[x], place[(x + 1) % n]) for x in range(n)]
    for gap in range(n - 1):                         # between place gap and place gap + 1
        steps = [x for x in range(n) if low[x] <= gap < high[x]]
        if len(steps) not in (2, 4):
            stop("%d steps pass over one gap" % len(steps))
        for a in range(len(steps)):
            for b in range(a):
                x, y = steps[b], steps[a]            # x < y
                if y - x > half:
                    x, y = y, x + n
                same_direction = (place[x] < place[(x + 1) % n]) == (place[y % n] < place[(y + 1) % n])
                if not same_direction:
                    opposite.add((x, y - x))
                elif low[x] < low[y % n] and high[y % n] < high[x] or low[y % n] < low[x] and high[x] < high[y % n]:
                    parallel.add((x, y - x))
    if any((x + digits[t - 1]) % 3 != 2 for x, t in opposite | parallel):
        stop("a pair of steps in the wrong class")
    return opposite, parallel


# ---------------------------------------------------------------- Step 5

def all_orders(n):
    """All orders with vertex 0 first in which, for every distance t, all edges {x, x+t} that the shift reverses have x in one
    class mod 3. The orders are built from the first place on. Returns the sets of digits that occur."""
    place = [None] * n
    found = set()
    half = n // 2

    def known(x, t):
        """1 if x comes before x+t, 0 if after, None if both are still free."""
        a, b = place[x % n], place[(x + t) % n]
        if a is None and b is None:
            return None
        return int(b is None or a is not None and a < b)

    def allowed(v, classes):
        classes = list(classes)
        for t in range(1, half + 1):
            for x in {(v - 1) % n, v, (v - t - 1) % n, (v - t) % n}:
                r, s = known(x, t), known(x + 1, t)
                if r is not None and s is not None and r != s:
                    if classes[t] is None:
                        classes[t] = x % 3
                    elif classes[t] != x % 3:
                        return None
        return classes

    def go(count, classes):
        if count == n:
            found.add(tuple((2 - c) % 3 for c in classes[1:]))
            return
        for v in range(1, n):
            if place[v] is None:
                place[v] = count
                more = allowed(v, classes)
                if more is not None:
                    go(count + 1, more)
                place[v] = None

    place[0] = 0
    go(1, [None] * (half + 1))
    return found


order = data["order"]
digits = [int(z) for z in data["defining_sequence"]]
sizes, turned = step_1(order, digits)
print("n = 141: every edge lies in one part, parts", sizes, "edges; the shift reverses %d edges, all in the last part" % turned)
if step_2(order) != digits:
    stop("the parts found from the order are different")
print("n = 141: the order alone gives the same parts")
opposite, parallel = step_4(order, digits)
if sorted((x, x + t) for x, t in parallel) != sorted(map(tuple, data["same_direction_edges"])):
    stop("the table with 14 edges")
print("n = 141: %d pairs of steps in opposite directions, %d in the same direction" % (len(opposite), len(parallel)))
if len(opposite) + len(parallel) != turned or max(t for _, t in opposite) != 70:
    stop("the pairs of steps do not match the reversed edges")

last = 141
while last < 501:
    order, digits = six_more(order, digits)
    last = len(order)
    if step_2(order) != digits:
        stop("n = %d" % last)
    if last in (147, 153, 201, 261):
        sizes, turned = step_1(order, digits)
        opposite, parallel = step_4(order, digits)
        if len(opposite) + len(parallel) != turned or len(parallel) != 14:
            stop("the pairs of steps for n = %d" % last)
        print("n = %d: parts" % last, sizes, "edges, the shift reverses %d edges, all in the last part" % turned)
print("n = 147, 153, ..., %d: the order gives one part for every edge" % last)

# a change has to be noticed
order = data["order"]
for j in range(140):
    x, y = order[j], order[j + 1]
    changed = order[:j] + [y, x] + order[j + 2:]
    if step_2(changed) is not None:
        stop("the places %d and %d can be exchanged" % (j, j + 1))
print("n = 141: after exchanging the vertices at any two neighboring places no partition fits")

for n in (6, 9, 12, 15):
    found = all_orders(n)
    print("n = %d, all orders: %d of the %d partitions with {0, 1} in the first part can be directed" % (n, len(found), 3 ** (n // 2 - 1)))
    if (n % 2 == 1) != (len(found) == 0) or n == 6 and len(found) != 4:
        stop("small n")
print("CONFIRMED")
