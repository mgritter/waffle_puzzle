import itertools
import random

class RandIndexNode(object):
    def __init__( self, common, edges = [] ):
        self.common = common
        self.edges = edges

    # vertices should be the vertices of e in some random order
    def add_edge( self, e ):
        self.edges.append( e )
        
    def all_intersect( self, x ):
        """Return true if all edges in the collection intersect `x`."""
        if self.common in x:
            return True

        for e in self.edges:
            if not x.intersection(e):
                return False
        return True
        
class Hypergraph(object):
    def __init__( self ):
        self.vertices = set()
        self.hyperedges = []
        self.index = {}
        self.vertices_o = None
        
    def ordered_vertices( self ):
        if self.vertices_o is None:
            self.vertices_o = list( sorted( self.vertices ) )
        return self.vertices_o
        
    def add_vertex( self, v ):
        self.vertices.add( v )

    def _index_edge( self, edge ):
        key = random.choice( list( edge ) )
        try:
            self.index[key].add_edge( edge )
        except KeyError:
            self.index[key] = RandIndexNode( key, [edge] )
    
    def add_hyperedge( self, e ):
        edge = set( e )
        self.vertices.update( edge )
        self.hyperedges.append( edge )
        self._index_edge( edge )

    def rebuild( self ):
        for e in self.hyperedges:
            self._index_edge( e )
        
    def __str__( self ):
        edges = ", ".join( str( e ) for e in self.hyperedges )
        return f"Hypergraph({edges})"
        
    def k_traces( self, k ):
        """The set of k-traces realized by the graph's hyperedges.
        All k-traces (T,S) such that there exists a hyperedge F such that
        F intersect S = T."""
        # Slow way:
        # Enumerate all subsets S of size k.
        # Check intersection with each hyperedge.
        traces = []
        for s in itertools.combinations( self.vertices, k ):
            s = frozenset(s)
            distinct = set()
            for f in self.hyperedges:
                t = s.intersection(f)
                distinct.add( t )
            for t in distinct:
                traces.append( Trace(t, s, self) )
        return traces
    
    def k_traces_not_realized( self, k ):
        """A generator over the k-traces _not_ realized by the graph's hyperedges."""
        # Enumerate all subsets S of size k.
        # Find some T subset S, such that no F intersect S = T
        for s in itertools.combinations( self.vertices, k ):
            s = frozenset(s)
            distinct = set()
            for f in self.hyperedges:
                t = s.intersection(f)
                distinct.add( t )
            if len( distinct ) != 2 ** k:
                for i in range( k + 1 ):
                    for t in itertools.combinations( s, i ):
                        t = frozenset( t )
                        if t not in distinct:
                            yield Trace( t, s, self )

    def k_compatible( self, k, E ):
        """True if traces_k(E) is a subset of traces_k(H).
        "i.e., for each k-subset S subset V(H) there exists F in H such
        that E intersect S = F intersect S"."""
        # Slow way:
        # Enumerate the k-subsets.
        # Check if some F exists.
        E = frozenset( E )
        for s in itertools.combinations( self.vertices, k ):
            s = frozenset(s)
            exists = any( E.intersection(f) == s.intersection(f)
                for f in self.hyperedges )
            if not exists:
                return False
            
        return True

    def k_ext( self, k ):
        """The k-extension of H.
        A hypergraph on V(H) consisting of the k-compatible subsets of V(H)."""
        # Slow way:
        # Enumerate all the subsets of the vertices
        # Check if they are k-compatible?
        new_edges = [ set(e)
                      for i in range( len( self.vertices ) )
                      for e in itertools.combinations( self.vertices, i )
                      if self.k_compatible( k, e ) ]
        h = Hypergraph()
        h.vertices = self.vertices
        h.hyperedges = new_edges
        return h

    def is_shattered( self, U ):
        """Determine whether U is shattered in K.
        "If for all U' subset U, there exists F in H such that
        F intersect U = U', i.e., (U', U) in traces_|U|(H) for
        all U' subset U." """
        U = set(U)
        for i in range( len( U ) + 1 ):
            for u_prime in itertools.combinations( U, i ):
                u_prime = set( u_prime )
                exists = any( f.intersection(U) == u_prime 
                              for f in self.hyperedges )
                if not exists:
                    return False
        return True

    def largest_shattered( self ):
        dim = 0
        largest_shattered = None
        for i in range( len( self.vertices ) + 1 ):
            for u in itertools.combinations( self.vertices, i ):
                if self.is_shattered( u ):
                    largest_shattered = u
                    dim = len( largest_shattered )
                    break
            if dim != i:
                return dim, largest_shattered
        return dim, largest_shattered

    def is_transversal_slow(self, X):
        """Determine whether the vertex set X is a transversal.
        That is, X intersect F is nonempty for all hyperedges F."""
        X = frozenset(X)
        return all( len( X.intersection( f ) ) > 0 for f in self.hyperedges )

    def is_transversal(self, X):
        """Determine whether the vertex set X is a transversal.
        That is, X intersect F is nonempty for all hyperedges F."""
        X = frozenset(X)
        return all( v.all_intersect(X) for v in self.index.values() )

    def partial_hypergraph_excluding( self, i, X ):
        """Return a hypergraph excluding the vertex i consisting only
        of edges whose intersection with X is exactly {i}.

        This is A_i(X) in [Boros 2004].
        """
        X = frozenset( X )
        si = frozenset( [i] )
        a_ix = Hypergraph()
        a_ix.hyperedges = [ A.difference( si )
                            for A in self.hyperedges
                            if X.intersection( A ) == si
                            and A.difference( si ) ]
        # Trim the vertex set down to match.
        a_ix.vertices = set()
        for f in a_ix.hyperedges:
            a_ix.vertices.update( f )

        # Rebuild if nonempty
        if a_ix.vertices:
            a_ix.rebuild()
        return a_ix

    def is_i_minimal_transversal( self, i, X ):
        # X is a superset of vertices[i..n] (1-based index)
        # X is a transversal of A
        # X \ {j} is *not* a transversal for all j in
        #             X intersect vertices[1...i-1]
        X = frozenset( X )
        v = self.ordered_vertices()
        v_i_n = frozenset( v[i-1:] )        
        if not v_i_n.issubset( X ):
            return False

        # Look for a proof that one of the vertices in X (in v[1...i])
        # is not required; then X is not minimal.
        #
        # If `u` appears as a singleton of X with E, then `u` is required.
        # If `u` only appears in non-singleton, then `u` could be
        # safely removed.  Every intersection would still be nonempty.
        # 
        required = set()
        for e in self.hyperedges:
            test = X.intersection( e )
            if len( test ) == 0:
                return False
            if len( test ) == 1:
                for r in test:
                    required.add( r )

        not_required = X.difference( required )
        v_1_i = v[:i-1]
        if not_required.intersection( v_1_i ):
            return False
        
        return True

                

def _try_int( x ):
    try:
        return int( x )
    except ValueError:
        return x
    
def load_hypergraph( f ) -> Hypergraph:
    h = Hypergraph()
    for line in f:
        text = line.split( "#", 1 )
        text = text[0].strip()
        if text == "" or text == "vertices":
            continue
        if text == "edges":
            break
        h.add_vertex( _try_int( text ) )

    for line in f:
        text, _  = line.split( "#", 1 )
        text = text.strip()
        edge = [ _try_int( v  ) for v in text.split( ' ' ) ]
        h.add_hyperedge( edge )

    return h

class Trace(object):
    def __init__( self, T, S, hyperg ):
        self.T = set( T )
        self.S = set( S )
        self.of_hypergraph = hyperg
        assert self.S.issubset( hyperg.vertices )
        assert self.T.issubset( self.S )

    def size( self ):
        return len( self.S )

    def realized_by( self, F ):
        """F realizes (T,S) if F intersect S = T."""
        return set( F ).intersect( self.S ) == self.T

    def __str__( self ):
        if len( self.T ) == 0:
            t = "{}"
        else:
            t = str( self.T )
            
        if len( self.S ) == 0:
            s = "{}"
        else:
            s = str( self.S )

        return f"Trace({t}, {s})"
            
            

if __name__ == "__main__":
    import sys
    with open( sys.argv[1], "r" ) as f:
        h = load_hypergraph( f )
    print( h )
           
