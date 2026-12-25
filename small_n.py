"""The search for small odd n that is mentioned in Section 5 of the paper. The theorem does not depend on it.

Usage: python3 small_n.py N      (N an odd multiple of 3; needs the SAT solver CaDiCaL as the command cadical)

Writes the question "is there an order of 0, ..., N-1 such that for every distance t = 1, ..., (N-1)/2 all edges {x, x+t} that the
shift reverses have x in one class mod 3?" as a propositional formula and gives it to the solver. If there is no such order, then no
partition of K_N into three parts has a transitive orientation of the kind that is wanted. With N = 33 this takes a second, with
N = 75 a few minutes.

Variables: b(x,y) for x < y means that x comes before y; r(t,c) means that the class for the distance t is c.
Two things are assumed without loss of generality. Vertex 0 comes first, because the question does not change if the cycle is rotated.
Vertex 1 comes before vertex N-1, because it does not change if the cycle is reflected.
"""
import os
import subprocess
import sys
import tempfile
import time

if len(sys.argv) != 2 or int(sys.argv[1]) % 6 != 3:
    sys.exit("usage: python3 small_n.py N, where N is an odd multiple of 3")
n = int(sys.argv[1])
start = time.time()
number = {}


def var(*key):
    return number.setdefault(key, len(number) + 1)


def before(x, y):
    x, y = x % n, y % n
    return var("b", x, y) if x < y else -var("b", y, x)


clauses = []
for x in range(n):                                   # the relation "comes before" is transitive
    for y in range(x + 1, n):
        for z in range(y + 1, n):
            p, q, r = before(x, y), before(y, z), before(x, z)
            clauses += [(-p, -q, r), (p, q, -r)]
clauses += [(before(0, y),) for y in range(1, n)]
clauses.append((before(1, n - 1),))
# As 0 comes first, the edge {N-1, 0} is reversed. So the class for t = 1 is N-1, which is 2 mod 3, and between two multiples of 3
# the order goes only up or only down. These clauses follow from the others and only help the solver.
for m in range(0, n, 3):
    for x in (m + 1, m + 2):
        u, v = before(m, m + 1), before(x, x + 1)
        clauses += [(-u, v), (u, -v)]
for t in range(1, (n - 1) // 2 + 1):
    classes = [var("r", t, c) for c in range(3)]
    clauses.append(tuple(classes))
    clauses += [(-classes[c], -classes[d]) for c in range(3) for d in range(c)]
    for x in range(n):
        now, then = before(x, x + t), before(x + 1, x + t + 1)
        for c in range(3):
            if c != x % 3:
                clauses += [(-classes[c], -now, then), (-classes[c], now, -then)]

with tempfile.TemporaryDirectory() as folder:
    name = os.path.join(folder, "formula.cnf")
    with open(name, "w") as f:
        f.write("p cnf %d %d\n" % (len(number), len(clauses)))
        f.writelines(" ".join(map(str, c)) + " 0\n" for c in clauses)
    run = subprocess.run(["cadical", "-q", name], stdout=subprocess.PIPE, universal_newlines=True)
if run.returncode == 20:
    print("n = %d: there is no such order (%d variables, %d clauses, %.1f s)" % (n, len(number), len(clauses), time.time() - start))
elif run.returncode == 10:
    true = {int(z) for line in run.stdout.splitlines() if line.startswith("v ") for z in line.split()[1:]}
    earlier = [sum((before(y, x) in true) for y in range(n) if y != x) for x in range(n)]
    print("n = %d: order found:" % n, sorted(range(n), key=earlier.__getitem__))
else:
    print("n = %d: the solver gave no answer" % n)
