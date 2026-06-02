import math
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

# ----- Window -----
WIDTH, HEIGHT = 1000, 600

# ----- Runway geometry (top-down) -----
RW_LEFT, RW_RIGHT = 120, 880
RW_BOTTOM, RW_TOP = 235, 365
RW_CY = (RW_TOP + RW_BOTTOM) / 2          # centre 300
RW_H = (RW_TOP - RW_BOTTOM)               # 130

# ----- Plane animation state -----
plane_x = RW_LEFT + 40
plane_y = RW_CY
plane_scale = 1.0
ROTATE_X = 640
speed = 4.5
trail = []                                # contrail points


def init():
    glClearColor(0.13, 0.16, 0.22, 1.0)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glEnable(GL_LINE_SMOOTH)
    glEnable(GL_POINT_SMOOTH)
    glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, WIDTH, 0, HEIGHT)
    glMatrixMode(GL_MODELVIEW)


# ---------- helpers ----------
def disc(cx, cy, r, seg=26):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        glVertex2f(cx + r * math.cos(a), cy + r * math.sin(a))
    glEnd()


def rect(x0, y0, x1, y1):
    glBegin(GL_QUADS)
    glVertex2f(x0, y0); glVertex2f(x1, y0)
    glVertex2f(x1, y1); glVertex2f(x0, y1)
    glEnd()


def text(x, y, s, font=GLUT_BITMAP_HELVETICA_18):
    glRasterPos2f(x, y)
    for ch in s:
        glutBitmapCharacter(font, ord(ch))


# ---------- scene ----------
def draw_background():
    # Vertical gradient grass field
    glBegin(GL_QUADS)
    glColor3f(0.15, 0.38, 0.20); glVertex2f(0, HEIGHT); glVertex2f(WIDTH, HEIGHT)
    glColor3f(0.30, 0.55, 0.28); glVertex2f(WIDTH, 0);  glVertex2f(0, 0)
    glEnd()


def draw_apron_and_buildings():
    # Apron (concrete) in front of terminal
    glColor3f(0.55, 0.56, 0.58)
    rect(140, 18, 470, 110)

    # Terminal building
    glColor3f(0.22, 0.27, 0.36)
    rect(150, 28, 460, 95)
    glColor3f(0.30, 0.36, 0.48)               # roof highlight strip
    rect(150, 88, 460, 95)
    # Gate windows
    glColor3f(0.55, 0.80, 0.95)
    for gx in range(170, 450, 28):
        rect(gx, 60, gx + 16, 82)
    glColor3f(1.0, 1.0, 1.0)
    text(230, 40, "TERMINAL", GLUT_BITMAP_HELVETICA_12)

    # Control tower (top-down circle with cab + rotating-look beacon)
    tx, ty = 600, 70
    glColor3f(0.30, 0.33, 0.40); disc(tx, ty, 26)
    glColor3f(0.45, 0.50, 0.60); disc(tx, ty, 16)
    glColor4f(0.30, 1.0, 0.45, 0.9); disc(tx, ty, 6)


def draw_taxiways():
    # Two taxiways linking apron to runway
    for tx0 in (300, 560):
        glColor3f(0.26, 0.27, 0.30)
        rect(tx0, 110, tx0 + 55, RW_BOTTOM)
        # Yellow dashed taxi centerline
        glColor3f(0.95, 0.80, 0.10)
        y = 118
        while y < RW_BOTTOM - 6:
            rect(tx0 + 25, y, tx0 + 29, y + 14)
            y += 24


def draw_runway():
    # Asphalt with subtle top-to-bottom shading for depth
    glBegin(GL_QUADS)
    glColor3f(0.26, 0.26, 0.28); glVertex2f(RW_LEFT, RW_TOP); glVertex2f(RW_RIGHT, RW_TOP)
    glColor3f(0.16, 0.16, 0.18); glVertex2f(RW_RIGHT, RW_BOTTOM); glVertex2f(RW_LEFT, RW_BOTTOM)
    glEnd()


def draw_markings():
    glColor3f(0.93, 0.93, 0.93)

    # Side edge stripes
    rect(RW_LEFT + 60, RW_TOP - 6, RW_RIGHT - 60, RW_TOP - 3)
    rect(RW_LEFT + 60, RW_BOTTOM + 3, RW_RIGHT - 60, RW_BOTTOM + 6)

    # Piano-key thresholds (both ends)
    for base, d in ((RW_LEFT + 16, +1), (RW_RIGHT - 16, -1)):
        for i in range(7):
            x = base + d * i * 14
            x0, x1 = sorted((x, x + d * 8))
            rect(x0, RW_BOTTOM + 12, x1, RW_TOP - 12)

    # Touchdown-zone bars near each threshold
    for base, d in ((RW_LEFT + 175, +1), (RW_RIGHT - 175, -1)):
        for grp in range(3):
            gx = base + d * grp * 55
            rect(gx, RW_CY + 14, gx + d * 30, RW_CY + 22)
            rect(gx, RW_CY - 22, gx + d * 30, RW_CY - 14)

    # Aiming-point thick bars
    for base, d in ((RW_LEFT + 240, +1), (RW_RIGHT - 240, -1)):
        rect(base, RW_CY + 10, base + d * 55, RW_CY + 26)
        rect(base, RW_CY - 26, base + d * 55, RW_CY - 10)

    # Dashed centerline
    x = RW_LEFT + 130
    while x < RW_RIGHT - 130:
        rect(x, RW_CY - 3, x + 38, RW_CY + 3)
        x += 66

    # Designation numbers
    text(RW_LEFT + 95, RW_CY - 9, "27", GLUT_BITMAP_TIMES_ROMAN_24)
    text(RW_RIGHT - 125, RW_CY - 9, "09", GLUT_BITMAP_TIMES_ROMAN_24)


def draw_lights():
    glPointSize(4.0)
    glBegin(GL_POINTS)
    # White edge lights
    glColor3f(1.0, 0.95, 0.75)
    for x in range(RW_LEFT + 20, RW_RIGHT, 36):
        glVertex2f(x, RW_TOP + 5)
        glVertex2f(x, RW_BOTTOM - 5)
    # Green threshold lights (left) / red (right)
    glColor3f(0.25, 1.0, 0.35)
    for y in range(int(RW_BOTTOM), int(RW_TOP) + 1, 12):
        glVertex2f(RW_LEFT + 6, y)
    glColor3f(1.0, 0.25, 0.25)
    for y in range(int(RW_BOTTOM), int(RW_TOP) + 1, 12):
        glVertex2f(RW_RIGHT - 6, y)
    glEnd()

    # Approach lead-in lights off the left threshold
    glPointSize(3.0)
    glColor4f(1.0, 1.0, 0.85, 0.9)
    glBegin(GL_POINTS)
    for i in range(1, 8):
        glVertex2f(RW_LEFT - i * 12, RW_CY)
    glEnd()


def draw_contrail():
    n = len(trail)
    for i, (tx, ty) in enumerate(trail):
        a = (i + 1) / n * 0.5
        glColor4f(1.0, 1.0, 1.0, a)
        disc(tx, ty, 4 + i * 0.3)


def draw_plane():
    glPushMatrix()
    glTranslatef(plane_x, plane_y, 0.0)
    glScalef(plane_scale, plane_scale, 1.0)

    # Soft shadow underneath (only meaningful on the ground)
    if plane_y <= RW_CY + 2:
        glColor4f(0.0, 0.0, 0.0, 0.25)
        disc(-4, -6, 30, 18)

    # Main wings (swept, blue)
    glColor3f(0.16, 0.36, 0.72)
    glBegin(GL_TRIANGLES)
    glVertex2f(8, 5);  glVertex2f(-18, 40);  glVertex2f(-22, 5)
    glVertex2f(8, -5); glVertex2f(-18, -40); glVertex2f(-22, -5)
    glEnd()
    # Tailplane
    glBegin(GL_TRIANGLES)
    glVertex2f(-26, 4);  glVertex2f(-38, 20);  glVertex2f(-40, 4)
    glVertex2f(-26, -4); glVertex2f(-38, -20); glVertex2f(-40, -4)
    glEnd()

    # Fuselage (white, pointed nose)
    glColor3f(0.96, 0.96, 0.98)
    glBegin(GL_POLYGON)
    glVertex2f(48, 0); glVertex2f(22, 8); glVertex2f(-32, 6)
    glVertex2f(-38, 0); glVertex2f(-32, -6); glVertex2f(22, -8)
    glEnd()

    # Fuselage centre highlight
    glColor3f(0.80, 0.84, 0.90)
    rect(-30, -2, 40, 2)

    # Cockpit + cabin windows
    glColor3f(0.20, 0.55, 0.85)
    disc(34, 0, 3)
    glColor3f(0.35, 0.65, 0.90)
    for wx in range(20, -28, -8):
        rect(wx, -2, wx + 4, 2)

    # Red nose accent
    glColor3f(0.85, 0.16, 0.16)
    glBegin(GL_TRIANGLES)
    glVertex2f(48, 0); glVertex2f(34, 5); glVertex2f(34, -5)
    glEnd()

    glPopMatrix()


def draw_hud():
    # Top title bar
    glColor4f(0.10, 0.12, 0.18, 0.85)
    rect(0, HEIGHT - 38, WIDTH, HEIGHT)
    glColor3f(1.0, 1.0, 1.0)
    text(20, HEIGHT - 26, "INTERNATIONAL AIRPORT    RWY 09 / 27", GLUT_BITMAP_HELVETICA_18)

    status = "CLIMB" if plane_x > ROTATE_X else "TAKEOFF ROLL"
    glColor3f(0.30, 1.0, 0.45)
    text(WIDTH - 220, HEIGHT - 26, "STATUS: " + status, GLUT_BITMAP_HELVETICA_18)


def display():
    glClear(GL_COLOR_BUFFER_BIT)
    draw_background()
    draw_apron_and_buildings()
    draw_taxiways()
    draw_runway()
    draw_markings()
    draw_lights()
    draw_contrail()
    draw_plane()
    draw_hud()
    glutSwapBuffers()


def update(value):
    global plane_x, plane_y, plane_scale, trail

    plane_x += speed
    if plane_x > ROTATE_X:
        plane_y += 2.6
        plane_scale += 0.013
        # Emit contrail while climbing
        trail.append((plane_x - 40 * plane_scale, plane_y))
        if len(trail) > 26:
            trail.pop(0)

    if plane_y > HEIGHT + 120:
        plane_x = RW_LEFT + 40
        plane_y = RW_CY
        plane_scale = 1.0
        trail = []

    glutPostRedisplay()
    glutTimerFunc(16, update, 0)


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WIDTH, HEIGHT)
    glutInitWindowPosition(80, 80)
    glutCreateWindow(b"2D Airport Runway - Professional")
    init()
    glutDisplayFunc(display)
    glutTimerFunc(0, update, 0)
    glutMainLoop()


if __name__ == "__main__":
    main()
