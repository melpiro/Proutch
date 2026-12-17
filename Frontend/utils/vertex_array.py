
from dataclasses import dataclass

import pyglet
from pyglet.gl import *
from pyglet.graphics.shader import Shader, ShaderProgram


# ============================================================
# VERTEX
# ============================================================

@dataclass
class Vertex:
    position: tuple = (0.0, 0.0)
    color: tuple = (255, 255, 255, 255)
    uv: tuple = (0.0, 0.0)


# ============================================================
# SHADERS
# ============================================================

VERTEX_SHADER = """
#version 150 core

in vec2 position;
in vec4 colors;
in vec2 tex_coords;

out vec4 vertex_colors;
out vec2 texture_coords;

uniform WindowBlock
{
    mat4 projection;
    mat4 view;
} window;

void main()
{
    gl_Position = window.projection * window.view
                * vec4(position, 0.0, 1.0);

    vertex_colors = colors;
    texture_coords = tex_coords;
}
"""


FRAGMENT_SHADER = """
#version 150 core

in vec4 vertex_colors;
in vec2 texture_coords;

out vec4 final_color;

uniform sampler2D texture0;

void main()
{
    final_color = texture(texture0, texture_coords) * vertex_colors;
}
"""


# ============================================================
# VERTEX ARRAY
# ============================================================

class VertexArray:

    def __init__(self, size=0):
        self.vertices = [Vertex() for _ in range(size)]

        self.program = ShaderProgram(
            Shader(VERTEX_SHADER, "vertex"),
            Shader(FRAGMENT_SHADER, "fragment")
        )

        self.program["texture0"] = 0

        self.vertex_list = None
        self.vertex_count = 0

    def expand(self, additional_size, contents=None):
        if contents is not None:
            self.vertices.extend(contents)
        else:
            self.vertices.extend([Vertex() for _ in range(additional_size)])

    def splice(self, start_index, count):
        self.vertices = self.vertices[:start_index] + self.vertices[start_index + count:]

    # --------------------------------------------------------
    # GPU data
    # --------------------------------------------------------

    def _get_data(self):
        positions = []
        colors = []
        uvs = []

        for vertex in self.vertices:
            positions.extend(vertex.position)
            colors.extend(vertex.color)
            uvs.extend(vertex.uv)

        return positions, colors, uvs

    def _upload(self, mode):
        positions, colors, uvs = self._get_data()

        if self.vertex_list is None or self.vertex_count != len(self.vertices):
            if self.vertex_list is not None:
                self.vertex_list.delete()

            self.vertex_count = len(self.vertices)

            self.vertex_list = self.program.vertex_list(
                self.vertex_count,
                mode,
                position=("f", positions),
                colors=("Bn", colors),
                tex_coords=("f", uvs)
            )

        else:
            self.vertex_list.position[:] = positions
            self.vertex_list.colors[:] = colors
            self.vertex_list.tex_coords[:] = uvs

    # --------------------------------------------------------
    # Array interface
    # --------------------------------------------------------

    def __len__(self):
        return len(self.vertices)

    def __getitem__(self, index):
        return self.vertices[index]

    def __setitem__(self, index, vertex):
        self.vertices[index] = vertex

    def __iter__(self):
        return iter(self.vertices)

    # --------------------------------------------------------
    # Rendering
    # --------------------------------------------------------

    def draw(self, window, texture, mode=GL_TRIANGLES):
        if not self.vertices:
            return

        self._upload(mode)

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        self.program.use()

        glActiveTexture(GL_TEXTURE0)
        texture.bind()

        self.vertex_list.draw(mode)

        self.program.stop()

    # --------------------------------------------------------
    # Cleanup
    # --------------------------------------------------------

    def delete(self):
        if self.vertex_list is not None:
            self.vertex_list.delete()
            self.vertex_list = None

        self.program.delete()
