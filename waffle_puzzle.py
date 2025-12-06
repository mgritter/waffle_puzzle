from multisurface import MultiSurface
from grid import draw_grid
import cairo
import math
from bfs_search import minimal_puzzles_search
from graph_search import construct_graph, puzzles_graph_iterator

def count_puzzles_graph( N ):
    count_by_filled = {}
    for (filled, assigned_cols) in puzzles_graph_iterator( N ):
        count_by_filled[len(filled)] = \
            count_by_filled.get(len(filled),0) + 1

    for f in sorted(count_by_filled):
        print( f"{f} squares filled -- {count_by_filled[f]} puzzles" )

    
def show_puzzles( N ):
    # These are ordered by the size of "filled"
    puzzles = minimal_puzzles_search(N)
    prev_filled = None

    count_by_filled = {}
    
    ms = MultiSurface()
    for (filled,assigned_cols) in puzzles:
        # Picking just one puzzle
        #if assigned_cols != [5, 3, 1, 4, 2, 0]:
        #    continue
        
        count_by_filled[len(filled)] = \
            count_by_filled.get(len(filled),0) + 1
        if len( filled ) != prev_filled:
            ms.new_group()
            prev_filled = len( filled )

        def draw_cell( surface, x, y, width, height ):
            ctx = cairo.Context( surface )
            
            if (x,y) in filled:
                ctx.set_source_rgba(0.8, 0.0, 0.0, 1.0 )
                ctx.rectangle( 1, 1, width - 1, height - 1 )
                ctx.fill()
            elif assigned_cols[x] == y:
                ctx.set_source_rgba(0.0, 0.0, 0.5, 1.0 )
                ctx.arc( width / 2.0, height / 2.0, width / 3.0,
                         0, 2 * math.pi )
                ctx.set_line_width( 3.0 )
                ctx.stroke()
            else:
                pass
            
        img = draw_grid( N, draw_cell )
        ms.add_image( img )

    result = ms.layout()
    result.write_to_png( f"waffles-{N}.png" )

    for f in sorted(count_by_filled):
        print( f"{f} squares filled -- {count_by_filled[f]} puzzles" )
    
if __name__ == "__main__":
    import sys
    try:
        n = int( sys.argv[1] )
    except:
        n = 6

    construct_graph( n )
    count_puzzles_graph( n )
    #show_puzzles( n )
    
        
        
        
                 
        
        


