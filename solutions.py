## Enumerate all ways to fit exactly 1 dot per row and per column of
## an NxN grid, under a symmetry condition, such that no dot is within
## a king's move of another dot.

## (0,0) (0,1) (0,2)
## (1,0) (1,1), etc.

def rotate180( N, x, y ):
    """180 degree rotation of the point (x,y) on an NxN grid"""    
    return (N-1-x, N-1-y)

#   A B C D      P O N M
#   E F G H      L K J I
#   I J K L      H G F E
#   M N O P      D C B A

def search( N ):
    """Return a seequence of the positions of the grid points in
    each column."""

    ## Iterate on a particular column.
    def column( assigned_cols, remaining_rows, x ):
        if x == N:
            yield [assigned_cols[i] for i in range(N)]
            
        if x in assigned_cols:
            for soln in column( assigned_cols, remaining_rows, x+1 ):
                yield soln

        # Can't place in a row we've already used.
        avail = set( remaining_rows )
        
        # Can't place adjacent to an existing piece (only have to check
        # diagonals, orthogonal placement is structurally prohibited.)
        if x-1 in assigned_cols:
            ny_left = assigned_cols[x-1]
            avail.discard( ny_left-1 )
            avail.discard( ny_left+1 )
        if x+1 in assigned_cols:
            ny_right = assigned_cols[x-1]
            avail.discard( ny_right-1 )
            avail.discard( ny_right+1 )
            
        for y in avail:
            rot_x, rot_y = rotate180( N, x, y )
            assert( rot_x not in assigned_cols )

            # Do not place if rotation would interfere with self, or
            # with another placement
            if rot_x == x or rot_y == y:
                continue
            if abs( rot_x - x ) <= 1 and  abs( rot_y - y ) <= 1:
                continue

            if rot_x - 1 in assigned_cols:
                ny_left = assigned_cols[rot_x - 1]
                if abs( rot_y - ny_left ) <= 1:
                    continue
            if rot_x + 1 in assigned_cols:
                ny_right = assigned_cols[rot_x + 1]
                if abs( rot_y - ny_right ) <= 1:
                    continue
        
            nc = dict( assigned_cols )
            nc[x] = y
            nc[rot_x] = rot_y
            nr = [r for r in remaining_rows if r != y and r != rot_y ]
            for soln in column( nc, nr, x+1 ):
                yield soln

    if N % 2 == 0:
        for soln in column( {}, list(range(N)), 0 ):
            yield soln
    else:
        middle = N // 2
        for soln in column( {middle: middle},
                            list(y for y in range(N) if y != middle), 0 ):
            yield soln       
            
def show( assigned_cols ):
    N = len( assigned_cols )
    result = ""
    for y in range( N ):
        for x in range( N ):
            if assigned_cols[x] == y:
                result += "o"
            else:
                result += "."
        result += "\n"
    print( result )

def show_all( N ):
    for soln in search( N ):
        show( soln )

def analyze_positions( N ):
    byPosition = {}
    count = 0 
    for soln in search( N ):
        count += 1
        for x in range( N ):
            y = soln[x]
            if y < N / 2:
                byPosition[(x,y)] = byPosition.get((x,y),[]) + [soln]

    for (x,y),solns in byPosition.items():
        print( f"({x},{y}): {len(solns)}/{count} solutions" )


