I have some code that enumerates all(*) puzzles of the sort described here: https://mathstodon.xyz/@markgritter/115560997211394032

We have a waffle that is symemtric under 180 degree rotation.  Each square may be marked with a blueberry or raspberry compote.
Each row and column must have one blueberry, and blueberries may not be adjacent to each other (orthogonally or diagonally.)
The rasberry squares exclude blueberries, and form the initial state of the puzzle.

I first enumerated all possible solutions -- one blueberry in each row and column, with none diagonally adjacent, under 180-degree rotational symmetry.  Then I looked for squares that can be excluded (raspberries) so that only one solution remains possible.

The (*) is that to actually generate a puzzle from one of these minimal seeds, you could rotate any of the raspberry squares to its alternate location, and fill in any additional squares not part of the final solution.  I didn't enumerate all the ways you could provide that additional information, or scatter the squares across the top and bottom to obfuscate the pattern. (Also, there are puzzles that are mirror images of each other, which I didn't attempt to reduce.)

The enumeration shows that for a 6x6 grid there are:
118 puzzles with 5 squares filled
32 puzzles with 6 squares filled (and any five of them would not give a unique solution.)
206 puzzles with 7 squares filled

See [waffles-6.png](waffles-6.png) for a visualization of these minimal puzzles.  Other results are listed in [results.txt](results.txt).

#ProcJam
 