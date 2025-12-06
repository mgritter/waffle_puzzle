import cairo
from math import sqrt

# This is a utility for taking a lot of small drawings (surfaces)
# and aligning them in one big rectangle.  This takes care of
# computing the correct overall size, placement, etc.

class MultiSurface(object):
    def __init__( self ):
        self.groups = []

        # Size of the individual objects
        self.max_x = 0
        self.max_y = 0
        self.margin = 0

    def new_group( self ):
        self.groups.append( [] )
        
    def add_image( self, surface ):
        if len( self.groups ) == 0:
            self.new_group()

        self.max_x = max( self.max_x, surface.get_width() )
        self.max_y = max( self.max_y, surface.get_height() )
        self.groups[-1].append( surface )
        
    def add_group( self, surfaces ):
        for s in self.surfaces:
            self.max_x = max( self.max_x, s.get_width() )
            self.max_y = max( self.max_y, s.get_height() )
        self.groups.append( surfaces )
        
    def layout( self ) -> cairo.ImageSurface:
        # For this iteration, we're going to try to make the image
        # as square as possible ignoring groups, then make it a little
        # taller than it is wide to accommodate.
        #
        # Future ideas:
        #  - alternate group handling
        #  - specified aspect ratio or max width

        num_elements = sum( len(g) for g in self.groups )
        elem_width = int( sqrt( num_elements ) )

        surfaces = []
        positions = []
        i = 0
        j = 0
        for g in self.groups:
            for s in g:
                x = i * self.max_x
                y = j * self.max_y
                positions.append( (x,y ) )
                surfaces.append( s )
                i += 1
                if i == elem_width:
                    j += 1
                    i = 0
                
            if i != 0:
                # Start a new line to mark the group
                j += 1
                i = 0

        elem_height = j + 1 if i != 0 else j
        surface_width = elem_width * self.max_x
        surface_height = elem_height * self.max_y
        dest = cairo.ImageSurface(cairo.FORMAT_ARGB32,
                                  surface_width, surface_height )
        ctx = cairo.Context( dest )
        ctx.set_source_rgba( 1.0, 1.0, 1.0, 1.0 )
        ctx.paint()
        for i, s in enumerate( surfaces ):
            ctx.set_source_surface( s, positions[i][0], positions[i][1] )
            ctx.paint()
        
        return dest
        
