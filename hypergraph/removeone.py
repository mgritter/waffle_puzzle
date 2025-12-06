from .graph import Hypergraph

def remove_edge( h, r ):
    """Remove an edge _and_ any vertices attached to it."""
    g = Hypergraph()
    g.vertices = set( h.vertices )
    r = set( r )
    g.hyperedges = [ set(e) for e in h.hyperedges if e != r ]
    for v in r:
        g.vertices.remove( v )
    for e in g.hyperedges:
        e.difference_update( r )

    g.rebuild() # Index may be all shot
    return g        
    
