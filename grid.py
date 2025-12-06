import cairo

## Draw an imagesurface representing an NxN grid.

grid_size = 20
grid_border = 5

def draw_grid( N, callback_fn ) -> cairo.ImageSurface:
    s = cairo.ImageSurface( cairo.FORMAT_ARGB32,
                            2 * grid_border + N * grid_size,
                            2 * grid_border + N * grid_size )
    ctx = cairo.Context( s )
    for y in range( 0, N ):
        for x in range( 0, N ):
            ctx.set_source_rgba( 0.3, 0.3, 0.3, 1.0 )
            ctx.set_line_width(2)
            ctx.rectangle( grid_border + x * grid_size,
                           grid_border + y * grid_size,
                           grid_size,
                           grid_size )
            ctx.stroke()
            sub_surface = s.create_for_rectangle( grid_border + x * grid_size,
                                                  grid_border + y * grid_size,
                                                  grid_size,
                                                  grid_size )
            callback_fn( sub_surface, x, y, grid_size, grid_size )
    
    return s
    
