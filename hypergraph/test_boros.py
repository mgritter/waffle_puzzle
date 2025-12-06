import unittest
import itertools
from hypothesis import given, settings, strategies as st

from .graph import Hypergraph
from .boros import minimal_transversals, gen, find_largest_transversal_subset

def slow_minimal_transversals(h):
    transversals = []
    for r in range( 1, len( h.vertices ) + 1 ):
        for t in itertools.combinations( h.vertices, r ):
            if any( pt.issubset( t ) for pt in transversals ):
                continue

            if h.is_transversal( t ):
                transversals.append( frozenset(t) )
                
    return transversals
    
class TestTransversalSubset(unittest.TestCase):
    def test_buggy_case(self):
        h = Hypergraph()
        h.add_hyperedge( [1] )
        h.add_hyperedge( [2, 3] )
        h.add_hyperedge( [0, 3] )

        z = find_largest_transversal_subset( h, 4, set( [0, 1, 2, 3] ) )
        self.assertEqual( set([1, 3]), z)
        
        z = find_largest_transversal_subset( h, 3, set( [0, 1, 2, 3] ) )
        self.assertEqual( set([1, 2, 3]), z)

        z = find_largest_transversal_subset( h, 2, set( [0, 1, 2, 3] ) )
        self.assertEqual( set([1, 2, 3]), z)

    def test_complicated_subset(self):
        h = Hypergraph()
        h.add_hyperedge( [0,1] )
        h.add_hyperedge( [2,3] )
        h.add_hyperedge( [4,5] )
        h.add_hyperedge( [6,7] )
        h.add_hyperedge( [8,9] )
        z = find_largest_transversal_subset( h, 10, set( [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] ) )
        self.assertEqual( set([9,7,5,3,1]), z )

        z = find_largest_transversal_subset( h, 8, set( [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] ) )
        self.assertEqual( set([9,8,7,5,3,1]), z )
        

class TestBoros(unittest.TestCase):
    def test_single_edge(self):
        h = Hypergraph()
        h.add_hyperedge( [1,2] )

        m = list( gen( h, 1, set([1,2]) ) )
        self.assertIn( set([1]), m )
        self.assertIn( set([2]), m )
        self.assertEqual( 2, len( m ) )
        
        m2 = list( minimal_transversals( h ) )
        self.assertIn( set([1]), m2 )
        self.assertIn( set([2]), m2 )
        self.assertEqual( 2, len( m2 ) )

    def test_simple(self):
        h = Hypergraph()
        h.add_hyperedge( [1,2] )
        h.add_hyperedge( [3,1] )

        m = list( minimal_transversals( h ) )
        self.assertIn( set([1]), m )
        self.assertIn( set([2,3]), m )
        self.assertNotIn( set([1,2]), m )
        self.assertNotIn( set([1,3]), m )
        
    def test_singleton(self):
        h = Hypergraph()
        h.add_hyperedge( [1] )
        h.add_hyperedge( [2, 3] )

        m = list( minimal_transversals( h ) )
        self.assertIn( set([1, 2]), m )
        self.assertIn( set([1, 3]), m )
        self.assertEqual( 2, len( m ) )
        
    def test_disjoint(self):
        h = Hypergraph()
        h.add_hyperedge( [1, 2] )
        h.add_hyperedge( [3, 4] )
        h.add_hyperedge( [5, 6] )

        m = list( minimal_transversals( h ) )
        self.assertEqual( 2 * 2 * 2, len( m ) )

    def test_semidisjoint(self):
        h = Hypergraph()
        h.add_hyperedge( [1, 2, 3, 5] )
        h.add_hyperedge( [3, 4] )
        h.add_hyperedge( [5, 6] )

        m = list( minimal_transversals( h ) )
        self.assertIn( set([3, 5]), m )
        self.assertIn( set([3, 6]), m )
        
        self.assertIn( set([4, 5]), m )
        
        self.assertIn( set([1, 4, 6]), m )
        self.assertIn( set([2, 4, 6]), m )
        self.assertEqual( 5, len( m ) )

    def test_overlap(self):
        h = Hypergraph()
        h.add_hyperedge( [1, 2, 3, 4] )
        h.add_hyperedge( [2, 3, 4, 5] )

        m = list( minimal_transversals( h ) )
        self.assertIn( set([2]), m )
        self.assertIn( set([3]), m )
        self.assertIn( set([4]), m )
        self.assertIn( set([1, 5]), m )
        self.assertEqual( 4, len( m ) )

    def test_overlap_2(self):
        h = Hypergraph()
        h.add_hyperedge( [1, 2, 3, 4] )
        h.add_hyperedge( [2, 3, 4, 5] )
        h.add_hyperedge( [3, 4, 5, 6] )

        m = list( minimal_transversals( h ) )
        self.assertIn( set([3]), m )
        self.assertIn( set([4]), m )
        self.assertIn( set([1, 5]), m )
        self.assertIn( set([2, 6]), m )
        self.assertIn( set([2, 5]), m )
        self.assertEqual( 5, len( m ) )

        m = slow_minimal_transversals( h )
        self.assertEqual( 5, len( m ) )

    def test_singleton_2(self):
        h = Hypergraph()
        h.add_hyperedge( [0] )
        m = list( minimal_transversals( h ) )
        self.assertIn( set([0]), m )
        self.assertEqual( 1, len( m ) )

        m2 = slow_minimal_transversals( h )
        self.assertEqual( 1, len( m ) )
        

    def test_generated(self):
        h = Hypergraph()
        h.add_hyperedge( [1] )
        h.add_hyperedge( [2, 3] )
        h.add_hyperedge( [0, 3] )

        self.assertTrue( h.is_transversal( [0, 1, 2] ) )
        
        m = list( minimal_transversals( h ) )
        self.assertIn( set([1, 3]), m )
        self.assertIn( set([0, 1, 2]), m )
        self.assertEqual( 2, len( m ) )
        
        
    @settings(deadline=2000.0)
    @given(st.lists(st.sets(st.integers(min_value=0, max_value=100),min_size=1,max_size=3),max_size=5))
    def test_random(self, edges):
        for x,y in itertools.combinations( edges, 2 ):
            if x.issubset(y) or y.issubset(x):
                return
                        
        h = Hypergraph()
        for e in edges:
            h.add_hyperedge( e )

        print( h )
        m = list( minimal_transversals( h ) )
        print( m )
        m2 = slow_minimal_transversals( h )
        print( m2 )
        
        self.assertEqual( len(m2), len(m) )
        for e in m:
            self.assertIn( e, m2 )
        
        
if __name__ == '__main__':
    unittest.main()
