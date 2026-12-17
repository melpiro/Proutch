
============================================================
TILESET
============================================================

class Tileset:

    def __init__(self, name, tile_size):
        self.name = name
        self.tile_size = tile_size

        self.image = pyglet.image.load(
            f"./_resources/Tilesets/{name}.png"
        )
        self.texture = self.image.get_texture()

        self.texture.min_filter = GL_NEAREST
        self.texture.mag_filter = GL_NEAREST

        self.mask_to_atlas = MASKS.get(name, {})

    def get_tile_position(self, mask):
        positions = self.mask_to_atlas.get(mask)

        if positions is None:
            return 0, 0

        return positions[0]

    def get_uv(self, atlas_x, atlas_y):
        width = self.texture.width
        height = self.texture.height
        size = self.tile_size

        u0 = atlas_x * size / width
        u1 = (atlas_x + 1) * size / width

        v0 = 1.0 - (atlas_y + 1) * size / height
        v1 = 1.0 - atlas_y * size / height

        return u0, v0, u1, v1


class TileRenderer:

    def __init__(self, layer):
        self.layer = layer

        self.vertex_array = None

        # Rendering cache
        self._layer_revision = -1
        self._window_size = None
        self._tile_specs = []
        self._last_animation_signature = None

    # --------------------------------------------------------
    # Tile specifications
    # --------------------------------------------------------

    def _get_tile_specs(self, window):
        layer = self.layer

        if layer.fullscreen_mode:
            tiles_x = window.width // TILE_SIZE + 1
            tiles_y = window.height // TILE_SIZE + 1

            coordinates = (
                (x, y)
                for x in range(tiles_x)
                for y in range(tiles_y)
            )
        else:
            coordinates = iter(layer.tiles)

        specs = []

        for x, y in coordinates:
            atlas_x, atlas_y = layer.get_atlas_position(x, y)

            shift = 0

            if layer.fullscreen_mode:
                shift = (1.1 * x + 1.8 * y) * 0.2

            specs.append((x, y, atlas_x, atlas_y, shift))

        return specs

    # --------------------------------------------------------
    # Vertex generation
    # --------------------------------------------------------

    def _get_tile_vertices(self, spec):
        layer = self.layer

        x, y, atlas_x, atlas_y, shift = spec

        # Tile position
        x0 = x * TILE_SIZE
        y0 = y * TILE_SIZE

        x1 = x0 + TILE_SIZE
        y1 = y0 + TILE_SIZE

        # Animation
        if layer.animation_steps > 1:
            frame = int(
                layer.animation_frame + shift
            ) % layer.animation_steps
        else:
            frame = 0

        atlas_x += frame

        # Texture coordinates
        u0, v0, u1, v1 = layer.tileset.get_uv(
            atlas_x,
            atlas_y
        )

        # Two triangles
        return (
            Vertex((x0, y0), tex_coords=(u0, v1)),
            Vertex((x1, y0), tex_coords=(u1, v1)),
            Vertex((x1, y1), tex_coords=(u1, v0)),

            Vertex((x0, y0), tex_coords=(u0, v1)),
            Vertex((x1, y1), tex_coords=(u1, v0)),
            Vertex((x0, y1), tex_coords=(u0, v0)),
        )

    def _generate_vertices(self):
        vertices = []

        for spec in self._tile_specs:
            vertices.extend(self._get_tile_vertices(spec))

        return vertices

    # --------------------------------------------------------
    # Animation
    # --------------------------------------------------------

    def _get_animation_signature(self):
        layer = self.layer

        if layer.animation_steps <= 1:
            return ()

        return tuple(
            int(layer.animation_frame + spec[4])
            % layer.animation_steps
            for spec in self._tile_specs
        )

    def _update_animation(self):
        if self.vertex_array is None:
            return

        for i, spec in enumerate(self._tile_specs):
            vertices = self._get_tile_vertices(spec)

            for j, vertex in enumerate(vertices):
                self.vertex_array.vertices[i * 6 + j].tex_coords = (
                    vertex.tex_coords
                )

        self._last_animation_signature = self._get_animation_signature()

    # --------------------------------------------------------
    # Geometry
    # --------------------------------------------------------

    def _rebuild(self, window):
        self.delete()

        self._tile_specs = self._get_tile_specs(window)

        vertices = self._generate_vertices()

        if vertices:
            self.vertex_array = VertexArray(len(vertices))
            self.vertex_array.vertices[:] = vertices

        self._layer_revision = self.layer.revision
        self._window_size = (window.width, window.height)
        self._last_animation_signature = self._get_animation_signature()

    # --------------------------------------------------------
    # Rendering
    # --------------------------------------------------------

    def render(self, window):
        window_size = (window.width, window.height)

        # Rebuild geometry when necessary.
        if (
            self._layer_revision != self.layer.revision
            or (
                self.layer.fullscreen_mode
                and self._window_size != window_size
            )
        ):
            self._rebuild(window)

        if self.vertex_array is None:
            return

        # Update animated texture coordinates only when needed.
        signature = self._get_animation_signature()

        if signature != self._last_animation_signature:
            self._update_animation()

        self.vertex_array.draw(
            texture=self.layer.tileset.texture,
            mode=GL_TRIANGLES
        )

    # --------------------------------------------------------
    # Cleanup
    # --------------------------------------------------------

    def delete(self):
        if self.vertex_array is not None:
            self.vertex_array.delete()
            self.vertex_array = None
