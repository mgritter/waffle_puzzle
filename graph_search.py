from solutions import search
import itertools

import sys
from hypergraph import Hypergraph, remove_edge
from hypergraph.boros import minimal_transversals

# Index each solution by which positions it includes.
# Refer to them by the index in the solutions array.
def partition_by_position( N, solutions ):
    byPosition = {}
    
    for (i,soln) in enumerate(solutions):
        for x in range( N ):
            y = soln[x]
            if y < N / 2:
                byPosition[(x,y)] = byPosition.get((x,y),[]) + [i]
    return byPosition

def soln_to_edge( N, soln ):
    return [ (x, soln[x]) for x in range( N ) if soln[x] < N / 2 ]

def construct_graph( N ):
    # Nodes are solutions.
    # Two vertices are connect by an edge if they share a blueberry
    # in the same location (in the upper half of the puzzle.)

    solutions = list(search(N))
    partitions = partition_by_position( N, solutions )

    with open( f"graph-{N}.dot", "w") as f:
        f.write( "graph {\n" )
        for i, s in enumerate( solutions ):
            f.write( f'  {i} [label="{s}"]\n' )

        for coord, solns in partitions.items():
            (x,y) = coord
            f.write( f'  p{x}x{y} [label="{coord}" shape=rect]\n' )

            for i in solns:
                f.write( f'  p{x}x{y} -- {i}\n' )
                
        f.write( "}\n" )
        
    # Hypergraph with vertices 1...N corresponding to squares and
    # hyperedges corresponding to solutions.

    vertices = list( sorted( partitions.keys() ) )
    with open( f"hypergraph-{N}.txt", "w") as f:
        i = 0
        f.write( "vertices\n" )
        for i, coord in enumerate(vertices):
            x, y = coord
            f.write( f'{i:<20}  # {x}x{y}\n' )

        f.write( "\nedges\n" )
        for soln in solutions:
            vx = [ vertices.index( (x, soln[x]) )
                   for x in range( N )
                   if soln[x] < N / 2 ]
            edge = " ".join( str(v) for v in vx )
            f.write( f"{edge:<20}  # {soln}\n" )
            
def puzzles_graph_iterator( N ):
    solutions = list(search(N))

    h = Hypergraph()
    for soln in solutions:
        h.add_hyperedge( soln_to_edge( N, soln ) )

    for soln in solutions:
        g = remove_edge( h, soln_to_edge( N, soln ) )

        print( "solution: ", soln )
        #print( "graph: " , g )

        count = 0
        for t in minimal_transversals( g ):
            #print( t )
            count += 1
            yield (list(t), soln) 

        print( "puzzles: ", count )
    
