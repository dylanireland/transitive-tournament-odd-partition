"""First check of the orders in the paper "Partitioning transitive tournaments of odd order into three shifted copies of a digraph".

Usage: python3 verify.py          (Python 3.8 or later, no packages, the file order.json in the same folder)
The last line has to be CONFIRMED.

The question. The vertices of the complete graph K_n are 0, ..., n-1, and the shift moves x to x+1 (and n-1 to 0).
Wanted are three sets F_0, F_1, F_2 of edges and an order of the vertices such that
  1. every edge lies in exactly one of the three sets,
  2. the shift moves F_0 onto F_1 and F_1 onto F_2,
  3. the same holds with directions, if every edge points to the vertex that comes later in the order.
It was conjectured that this is impossible for odd n. This program builds the sets and the orders from the words S and w in
order.json and compares the sets, for several odd n from 141 on. It also checks the steps of the proof: the four words that are
read from the order, the table with 14 edges, and the number of edges that the shift reverses.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "order.json"), encoding="ascii") as f:
    DATA = json.load(f)


def need(condition, message):
    if not condition:
        raise SystemExit("ERROR: " + message)


# ---------------------------------------------------------------- the conditions of the question

def three_parts(sequence, n):
    """The sets F_0, F_1, F_2: the edge {x, x+t} lies in F_j with j = x + sequence[t-1] mod 3."""
    parts = [set(), set(), set()]
    for t, a in enumerate(sequence, 1):
        for x in range(n):
            parts[(x + a) % 3].add(frozenset((x, (x + t) % n)))
    return parts


def shift_edges(edges, n):
    return {frozenset((v + 1) % n for v in e) for e in edges}


def with_directions(edges, place):
    """Every edge as a pair (earlier vertex, later vertex)."""
    return {tuple(sorted(e, key=place.__getitem__)) for e in edges}


def is_partition(parts, n):
    all_edges = {frozenset((u, v)) for u in range(n) for v in range(u)}
    return parts[0] | parts[1] | parts[2] == all_edges and sum(map(len, parts)) == len(all_edges)


def shift_moves_parts(parts, n):
    return all(shift_edges(parts[j], n) == parts[(j + 1) % 3] for j in range(3))


def directions_are_kept(parts, order):
    n = len(order)
    place = {v: p for p, v in enumerate(order)}
    arcs = [with_directions(part, place) for part in parts]
    return all({((u + 1) % n, (v + 1) % n) for u, v in arcs[j]} == arcs[j + 1] for j in (0, 1))


def is_answer(sequence, order):
    n = len(order)
    parts = three_parts(sequence, n)
    return (sorted(order) == list(range(n)) and is_partition(parts, n) and shift_moves_parts(parts, n)
            and directions_are_kept(parts, order))


# ---------------------------------------------------------------- the words S and w

def word_S(i):
    s = DATA["word_S"]
    return "0" + s["X"] + "A" * (3 * i) + s["Y"] + "Q" + s["Z"] + "P" + "D" * (3 * i) + s["U"] + "T"


def word_w(i):
    return DATA["word_w"]["V"] + "R" * (3 * i) + DATA["word_w"]["W"]


def order_from_word(S):
    """The vertices from the first to the last one, and the four turning points 0, P, Q, T."""
    n = len(S)
    P = S.count("A") + 1
    Q = P + S.count("B") + 1
    T = Q + S.count("C") + 1
    supply = {"A": iter(range(1, P)), "B": iter(range(Q - 1, P, -1)), "C": iter(range(Q + 1, T)),
              "D": iter(range(n - 1, T, -1)), "0": iter([0]), "P": iter([P]), "Q": iter([Q]), "T": iter([T])}
    return [next(supply[letter]) for letter in S], (0, P, Q, T)


def sequence_from_word(w):
    """L(t) mod 3 for t = 1, ..., len(w) + 1."""
    result = [0]
    for letter in w:
        result.append((result[-1] + (letter == "L")) % 3)
    return result


# ---------------------------------------------------------------- the steps of the proof

def check_proof(i):
    S, w = word_S(i), word_w(i)
    order, (zero, P, Q, T) = order_from_word(S)
    n = len(order)
    N = (n - 1) // 2
    place = {v: p for p, v in enumerate(order)}
    turning = [x for x in range(n) if (place[x] > place[(x - 1) % n]) == (place[x] > place[(x + 1) % n])]
    need(turning == [0, P, Q, T] == [0, 33 + 3 * i, 48 + 3 * i, 84 + 3 * i], "the turning points")
    need(len(w) == N - 1 == 69 + 3 * i, "length of w")
    q, p = S.index("Q"), S.index("P")

    def read(text, left, right):
        return "".join("L" if z == left else "R" for z in text if z in (left, right))

    words = {"0": read(S[1:p], "D", "A"), "P": read(S[q + 1:p][::-1], "A", "B"),
             "Q": read(S[q + 1:p], "B", "C"), "T": read(S[q + 1:-1][::-1], "C", "D")}
    need([len(words[e]) for e in "0PQT"] == [69 + 3 * i, 24, 33, 64 + 3 * i], "lengths of the four words")
    need(all(w.startswith(word) for word in words.values()), "a word is not a beginning of w")
    # all edges that the shift reverses
    ascending = [place[(x + 1) % n] > place[x] for x in range(n)]
    same = []
    count = 0
    for t in range(1, N + 1):
        letters_L = w[:t - 1].count("L")
        for x in range(n):
            y = (x + t) % n
            if (place[x] < place[y]) != (place[(x + 1) % n] < place[(y + 1) % n]):
                count += 1
                need((x + letters_L) % 3 == 2, "a reversed edge outside F_2")
                if ascending[x] == ascending[y]:
                    same.append((x, y, t, letters_L))
    need(count == 208 + 6 * i, "number of reversed edges")
    table = [tuple(e) for e in DATA["example_141"]["same_direction_edges"]]
    expected = [(x + 3 * i, y + (6 * i if y > 84 else 3 * i)) for x, y in table]
    need([e[:2] for e in same] == expected, "the 14 edges of the table")
    return n, count, same


def main():
    # the examples of Sali, Simonyi and Tardos for even n, as a test of the conditions above
    known = [("000", [0, 1, 2, 5, 4, 3]),
             ("000121", [0, 6, 1, 7, 2, 8, 11, 5, 4, 10, 3, 9]),
             ("000120001121", [0, 1, 2, 23, 22, 21, 3, 9, 4, 10, 20, 5, 11, 8, 7, 19, 6, 18, 12, 13, 14, 17, 16, 15])]
    for text, order in known:
        need(is_answer([int(z) for z in text], order), "known example with n = %d" % len(order))
    print("known examples for n = 6, 12, 24: the conditions hold")

    need("".join(map(str, sequence_from_word(word_w(0)))) == DATA["example_141"]["defining_sequence"], "defining sequence")
    need(order_from_word(word_S(0))[0] == DATA["example_141"]["order"], "the order for n = 141 in the data file")

    print("   n   edges in each part   reversed edges   conditions")
    for i in (0, 1, 2, 3, 10, 30):
        order, _ = order_from_word(word_S(i))
        n = len(order)
        need(n == 141 + 6 * i, "wrong n")
        need(is_answer(sequence_from_word(word_w(i)), order), "the conditions fail for n = %d" % n)
        _, count, same = check_proof(i)
        print("%4d   %18d   %14d   hold" % (n, n * (n - 1) // 6, count))
        if i == 0:
            first = same
    print("reversed edges {x, y} with steps in the same direction for n = 141 (x, y, distance t, L(t), x + L(t)):")
    for x, y, t, letters_L in first:
        print("   %3d %3d   %2d   %2d   %2d" % (x, y, t, letters_L, x + letters_L))

    # the test must be able to fail
    S, w = word_S(0), word_w(0)
    sequence = sequence_from_word(w)
    parts = three_parts(sequence, len(S))
    tried = 0
    for j in range(1, len(S) - 2):
        if S[j] != S[j + 1]:
            order, _ = order_from_word(S)
            order[j], order[j + 1] = order[j + 1], order[j]
            need(not directions_are_kept(parts, order), "an altered order passes")
            tried += 1
    print("n = 141 with two neighbors of different letters exchanged in the order: %d cases, all refused" % tried)
    order, _ = order_from_word(S)
    for j in range(len(w)):
        other = w[:j] + ("L" if w[j] == "R" else "R") + w[j + 1:]
        need(not directions_are_kept(three_parts(sequence_from_word(other), len(S)), order), "an altered word w passes")
    print("n = 141 with one letter of w changed: %d cases, all refused" % len(w))
    print("CONFIRMED")


if __name__ == "__main__":
    main()
