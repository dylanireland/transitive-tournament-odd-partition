# Partitioning transitive tournaments of odd order into three shifted copies of a digraph

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.07618](https://hexagonmath.org/2612.07618).

This repository has a paper, [paper.tex](paper.tex), that answers a question of A. Sali, G. Simonyi and G. Tardos about
complete graphs [1], and two programs that check the answer. This page explains the question with teams and rankings.

## The question

Teams with the numbers 0, 1, ..., n-1 sit in a circle, and 0 comes after n-1. Every two teams play once. There is a
ranking, and the better team always wins.

We want to color the games red, green and blue. Take any game and replace both teams by their next neighbors in the
circle. This is called the shift. We ask for two things:

- The shift turns red games into green ones, green games into blue ones, and blue games into red ones.
- It respects the results of all red and all green games: if team 2 beats team 5 in a red game, then team 3 beats team 6
  in a green game.

Nothing is asked for the results when a blue game is shifted. If the results were respected there as well, then a win
of 0 against 1 would give a win of 1 against 2, and so on, until n-1 beats 0. This is a circle and not a ranking.

## Six teams

For six teams it works. The ranking is 0, 1, 2, 5, 4, 3, with the best team first. In the table 4-3 means that 4 beats
3.

| color | games |
| --- | --- |
| red | 0-1, 0-2, 0-3, 4-3, 5-3 |
| green | 1-2, 1-3, 1-4, 5-4, 0-4 |
| blue | 2-3, 2-4, 2-5, 0-5, 1-5 |

Every game in the second line is the shift of the game above it, with the same result, and so is every game in the
third line. If a blue game is shifted, the result turns around: 2 beats 3, but 4 beats 3.

## The answer for odd numbers

The number of teams has to be a multiple of 3. For even multiples of 3 there is always a solution. For odd numbers
Sali, Simonyi and Tardos searched with a computer, found nothing, and conjectured in 2018 that there is no solution.
They made the same conjecture for any other number of colors.

Both conjectures are false. The paper has a solution with three colors for 141 teams, and for every larger odd multiple
of 3: 147, 153, 159 and so on. So the second conjecture is false for three colors. For five colors the question is open.

## The solution for 141 teams

The circle is cut into four arcs at the teams 0, 33, 48 and 84. On the first and the third arc the rank gets worse from
each team to the next one, and on the other two it gets better.

| arc | teams | order in which they appear in the ranking |
| --- | --- | --- |
| A | 1 to 32 | 1, 2, 3, ... |
| B | 34 to 47 | 47, 46, 45, ... |
| C | 49 to 83 | 49, 50, 51, ... |
| D | 85 to 140 | 140, 139, 138, ... |

So the ranking can be written with 141 characters, the best team first. A letter says from which arc the next team
comes, and 0, Q, P and T are the teams 0, 48, 33 and 84:

    0 ADDAADDAAADDADADAAAAADADDAAADDAADDD ADDADDDADDDDDD
    Q ADCBADBDCCBDBDCCCBBACBADCBDCACACCCBCBDBACACCDBBACACBD
    P CCCDDCCDDDCCDCDDDDDCDCDCCDDDCCDDCCD T

It begins with 0, 1, 140, 139, 2, 3, 138, 137, 4, 5, 6, 136. The colors are given by a second word:

    RLLRRLLRRRLLRLRLRRRRRLRLLRRRLLRRLLL RLLRLLLRLLLLLLRLRLLLLRRLLRRLRRLRRL

Every game is played by a team x and the team t places after it, where t is at most 70. Count the letters L among the
first t-1 letters of this word and add x. If the sum leaves the remainder 0 when divided by 3, then the game is red, for
1 it is green, and for 2 it is blue.

For six more teams put three letters A into the first line at the gap, three letters D into the third line after P, and
three letters R into the second word at the gap. The numbers 33, 48 and 84 grow by 3. This can be repeated as often as
one likes.

## The idea of the proof

The shift may only turn around the results of blue games. For two arcs that meet at one of the teams 0, P, Q and T this
is easy to check. Go through the ranking from that team on, forward or backward, and write L for a team on the arc
before it and R for a team on the arc after it. The result has to be a beginning of the second word, and this is true in
all four cases. What remains are the pairs of arcs on which the rank changes in the same direction. There the shift
turns around the results of only 14 games, for every number of teams, and the paper lists them in a table.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes a few seconds. The last line has to be CONFIRMED.
The program builds the colors and the ranking from the two words, for several numbers of teams from 141 to 321, and
tests the two conditions game by game. It also checks the steps of the proof, and it accepts solutions from [1] for 6,
12 and 24 teams.

    python3 second_check.py

This shares no code with the first program. It starts from the plain list of the 141 teams, finds the colors again from
the ranking alone, and goes on up to 501 teams. It also tries all rankings of 6, 9, 12 and 15 teams. Both programs read
the file [order.json](order.json), which describes its own format. They run on GitHub after every change. The proof in
the paper does not depend on them.

## What is known for small odd numbers

For 3 and 9 teams there is no solution, by a proof in [1]. For the odd multiples of 3 from 15 to 81 a computer search
with the SAT solver CaDiCaL found none. This is not a proof: the answers of the solver were not checked by another
program. The program [small_n.py](small_n.py) does this search for one number and needs that solver. We do not know
the answer for the numbers from 87 to 135. The number 141 is the smallest one for which a solution was found, and
there may be smaller ones.

## Reference

1. A. Sali, G. Simonyi and G. Tardos, [Partitioning transitive tournaments into isomorphic
   digraphs](https://arxiv.org/abs/1806.00729), *Order* 38 (2021), 211-228. The two conjectures are at the end.

The paper has the full list of references. How the work was made is stated in the Acknowledgments of the paper.

## License and citation

Programs: MIT License. Paper, data and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
