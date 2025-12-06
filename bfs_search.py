from solutions import search

def showX( assigned_cols, filled_squares ):
    N = len( assigned_cols )
    result = ""
    for y in range( N ):
        for x in range( N ):
            if (x,y) in filled_squares:
                result += "X"
            elif assigned_cols[x] == y:
                result += "o"
            else:
                result += "."
        result += "\n"
    print( result )

def squares_after( N, my, mx ):
    return  [ (x,y)
              for y in range(my, N/2)
              for x in range(N)
              if y > my or (y == my and x > mx ) ]
    
def minimal_puzzles_search( N ):
    # Nodes are ([filled squares], [remaining puzzles])
    # We only wan tto add a square that eliminates at least one puzzle.
    # We also want to add squares in order to avoid duplicates.
    
    start = ([], list(search(N)))
    queue = [start]
    puzzles = []

    # FIXME: what is the more efficient way to do this?
    prune_sets = []
    subset_checks = 0
    
    while len( queue ) > 0:
        filled, remaining = queue.pop(0)
        if len( remaining ) == 0:
            continue

        ff = set(filled)
        if any(s.issubset(ff) for s in prune_sets):
            continue
        subset_checks += len( prune_sets )
                
        if len( remaining ) == 1:
            puzzles.append( (filled, remaining[0]) )
            prune_sets.append( set(filled) )
            # showX( remaining[0], filled )
            continue

        if len( filled ) > 0:
            last_x, last_y = filled[-1]
        else:
            last_x = -1
            last_y = -1

        # Which positions might still include pieces (those are the only
        # ones worth trying to exclude.)
        # FIXME: carry this along in the node?
        used_positions = set()
        for soln in remaining:
            for x,y in enumerate(soln):
                # Exclude options in the bottom half, or ones we've already
                # explored using.
                if y < N/2 and (y > last_y or (y == last_y and x > last_x )):
                    used_positions.add( (x,y) )
                    
        # For each such position, what are the remaining solutions that
        # don't use it?
        not_by_position = {}
        for (x,y) in sorted(used_positions):
            not_by_position[(x,y)] = [
                soln for soln in remaining
                if soln[x] != y
            ]
            #print(f"Excluding {x},{y} leaves {len(not_by_position[(x,y)])} postiions" )
                                
        for coord, new_remaining in not_by_position.items():
            assert len(new_remaining) < len(remaining)
            queue.append( (filled + [coord], new_remaining) )

    return puzzles

