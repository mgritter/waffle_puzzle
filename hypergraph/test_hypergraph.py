import unittest
import itertools
from hypothesis import given, settings, strategies as st

from .graph import Hypergraph
from .boros import is_i_minimal_transversal

def simple_transversal_check( h, X ):
    X = frozenset(X)
    return all( len( X.intersection( f ) ) > 0 for f in h.hyperedges )

class TestTransversal(unittest.TestCase):
    def test_simple_case(self):
        h = Hypergraph()
        h.add_hyperedge( [1] )
        h.add_hyperedge( [2, 3] )

        self.assertTrue( h.is_transversal( [1, 2] ) )
        self.assertTrue( h.is_transversal( [1, 3] ) )
        self.assertTrue( h.is_transversal( [1, 2, 3] ) )
        self.assertFalse( h.is_transversal( [] ) )
        self.assertFalse( h.is_transversal( [1] ) )
        self.assertFalse( h.is_transversal( [2] ) )
        self.assertFalse( h.is_transversal( [3] ) )
        self.assertFalse( h.is_transversal( [2, 3] ) )

    @settings(deadline=2000.0)
    @given(st.lists(st.sets(st.integers(min_value=0, max_value=100),min_size=1,max_size=3),max_size=5))
    def test_random(self, edges):
        h = Hypergraph()
        for e in edges:
            h.add_hyperedge( e )

        for j in range( 1, len( h.vertices ) + 1 ):
            for ss in itertools.combinations( h.vertices, j ):
                is_t1 = h.is_transversal( ss )
                is_t2 = simple_transversal_check( h, ss )
                self.assertEqual( is_t1, is_t2 )

class TestIMinimalTransversal(unittest.TestCase):
    def test_simple_case(self):
        h = Hypergraph()
        h.add_hyperedge( [0, 1, 2] )
        h.add_hyperedge( [1, 2, 3] )

        self.assertTrue( h.is_i_minimal_transversal( 5, [1] ) )
        self.assertTrue( h.is_i_minimal_transversal( 5, [2] ) )
        self.assertTrue( h.is_i_minimal_transversal( 5, [0, 3] ) )
        self.assertFalse( h.is_i_minimal_transversal( 5, [1, 3] ) )
        self.assertFalse( h.is_i_minimal_transversal( 5, [2, 3] ) )
        self.assertFalse( h.is_i_minimal_transversal( 4, [2] ) )
        self.assertTrue( h.is_i_minimal_transversal( 4, [2, 3] ) )
        self.assertTrue( h.is_i_minimal_transversal( 2, [1, 2, 3] ) )
        self.assertFalse( h.is_i_minimal_transversal( 2, [0, 1, 2, 3] ) )
        self.assertFalse( h.is_i_minimal_transversal( 0, [2] ) )

    def test_subedge(self):
        h = Hypergraph()
        h.add_hyperedge( [0, 1] )
        h.add_hyperedge( [0] )
        self.assertTrue( h.is_i_minimal_transversal( 3, [0] ) )
        self.assertFalse( h.is_i_minimal_transversal( 2, [0] ) )
        self.assertFalse( h.is_i_minimal_transversal( 1, [0] ) )
        self.assertFalse( h.is_i_minimal_transversal( 3, [1] ) )
        self.assertFalse( h.is_i_minimal_transversal( 2, [1] ) )
        self.assertFalse( h.is_i_minimal_transversal( 1, [1] ) )
        self.assertFalse( h.is_i_minimal_transversal( 3, [0,1] ) )
        self.assertTrue( h.is_i_minimal_transversal( 2, [0,1] ) )
        self.assertTrue( h.is_i_minimal_transversal( 1, [0,1] ) )
        
        
    @settings(deadline=2000.0)
    @given(st.lists(st.sets(st.integers(min_value=0, max_value=100),min_size=1,max_size=3),max_size=5))
    def test_random(self, edges):
        h = Hypergraph()
        for e in edges:
            h.add_hyperedge( e )

        for j in range( 1, len( h.vertices ) + 1 ):
            for ss in itertools.combinations( h.vertices, j ):
                for k in range( 1, len( h.vertices ) + 1 ):
                    is_t1 = is_i_minimal_transversal( h, k, ss )
                    is_t2 = h.is_i_minimal_transversal( k, ss )
                    self.assertEqual( is_t1, is_t2, f"Is {ss} {k}-minimal" )

if __name__ == '__main__':
    unittest.main()
