from .graph import Hypergraph, load_hypergraph

def is_i_minimal_transversal( A, i, X ):
    # X is a superset of vertices[i..n] (1-based index)
    # X is a transversal of A
    # X \ {j} is *not* a transversal for all j in
    #             X intersect vertices[1...i-1]
    X = frozenset( X )
    v = A.ordered_vertices()
    v_i_n = frozenset( v[i-1:] )
    if not v_i_n.issubset( X ):
        return False
    if not A.is_transversal( X ):
        return False
    v_1_i = v[:i-1]
    for j in X.intersection( v_1_i ):
        X_prime = X.difference( [j] )
        if A.is_transversal( X_prime ):
            return False
    return True


def find_largest_transversal_subset( A, i, XuY ): 
    """ Find the lexiographically largest subset Z of X union Y that is
    an i-minimal transversal."""

    # What elements can we drop so that Z is still an i-minimal transversal?
    # We need [i ... n] subset Z, so only elements below v_i can dropped
    v = A.ordered_vertices()
    v_i = v[i-1]
    droppable = XuY.intersection( v[:i-1] )
    #print( f"Calculating {v_i}-minimal transversal by dropping {droppable} from {XuY}" )
    
    # Try dropping the smallest element of Z (initially XuY).
    # Anything that results in not a transversal has to be put back, but
    # keep going to check minimality.
    #
    # FIXME: transversal checking seems inefficient.
    Z = set( XuY )
    for v in sorted( droppable ): # smallest to largest
        Z.remove( v )
        if not A.is_transversal( Z ):
            #print( f"{Z} is not a transversal" )
            Z.add( v )

    return Z

def gen( A, i, X ):
    """Yield all minimal traversals of A.
    A = a hypergraph
    i = a one-based index into the first vertices of A
    X = an i-minimal traversal."""
    
    # Base case: X is a minimal transversal over all of A
    if i == len( A.vertices ) + 1:
        #print( f"gen({A.vertices}, --, {X})" )
        yield X
        return

    # X is a transversal even when removing i, so obviously not minimal,
    # recurse to remove other members.
    v_i = A.ordered_vertices()[i-1]
    X_prime = X.difference( [v_i] )
    #print( f"gen({A.vertices}, {v_i}, {X})" )
    if A.is_transversal( X_prime ):
        for t in gen( A, i+1, X_prime ):
            yield t
        return

    # recurse with full set first
    for t in gen( A, i+1, X ):
        yield t

    # Recursively generate the minimal transversals Y
    A_i_X_d = A.partial_hypergraph_excluding( v_i, X )
    # Short-cut if the hypergraph is empty
    if len( A_i_X_d.vertices ) == 0:
        return
    
    for Y in minimal_transversals( A_i_X_d ):
        #print( f"Y={Y} is a minimal traversal of {A_i_X_d}, i={v_i}, X={X}" )
        s = X.union(Y).difference( [v_i] )
        if A.is_i_minimal_transversal( i+1, s ):
            # Z should be "the lexicographically largest subset of X union Y such that Z is in A^{d_i}"
            Z = find_largest_transversal_subset( A, i, X.union(Y) )
            #print( f"X={X}, XuY={X.union(Y)}, Z={Z}" )
            if Z == X:
                for t in gen( A, i+1, s ):
                    yield t
    
def minimal_transversals( A ):
    # Special case: graphs with one hyperedge
    if len( A.hyperedges ) == 0:
        return
    
    if len( A.hyperedges ) == 1:
        for e in A.hyperedges:
            for v in e:
                yield set( [v] )
        return
    
    for t in gen( A, 1, A.vertices ):
        yield t

if __name__ == "__main__":
    import sys
    with open( sys.argv[1], "r" ) as f:
        h = load_hypergraph( f )
    print( h )
    for m in minimal_transversals( h ):
        print( m ) 
