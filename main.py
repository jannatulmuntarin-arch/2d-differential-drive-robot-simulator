
import pygame
import math

# --------------------------------------------------
# 1. INITIALIZE PYGAME
# --------------------------------------------------

pygame.init()

WIDTH = 1000
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Differential Drive Robot Simulator")

clock = pygame.time.Clock()

# --------------------------------------------------
# 2. COLORS
# --------------------------------------------------

BACKGROUND = (30, 30, 40)
GRID_COLOR = (65, 65, 80)
AXIS_COLOR = (180, 180, 200)
TEXT_COLOR = (190, 190, 205)

ORIGIN_COLOR = (255, 100, 100)

ROBOT_COLOR = (70, 150, 210)
WHEEL_COLOR = (15, 15, 25)
WHEEL_DETAIL = (180, 180, 190)
FRONT_MARKER_COLOR = (255, 210, 80)

PANEL_COLOR = (20, 20, 30)
PANEL_BORDER = (90, 90, 110)
PANEL_TITLE_COLOR = (255, 210, 80)

TRAJECTORY_COLOR = (255, 170, 90)

OBSTACLE_COLOR = (110, 115, 135)
OBSTACLE_BORDER = (190, 195, 215)
OBSTACLE_CENTER = (65, 70, 90)

COLLISION_COLOR = (255, 75, 75)
PAUSED_COLOR = (255, 210, 80)
RUNNING_COLOR = (100, 220, 140)

# --------------------------------------------------
# 3. COORDINATE SYSTEM
# --------------------------------------------------

CENTER_X = WIDTH // 2
CENTER_Y = HEIGHT // 2

GRID_SPACING = 25

# --------------------------------------------------
# 4. ROBOT SETTINGS
# --------------------------------------------------

START_X = float(CENTER_X)
START_Y = float(CENTER_Y)
START_ANGLE = 0

robot_x = START_X
robot_y = START_Y
robot_angle = START_ANGLE

robot_length = 190
robot_width = 110

HALF_LENGTH = robot_length / 2
HALF_WIDTH = robot_width / 2

wheel_base = 160

DEFAULT_BASE_SPEED = 120
DEFAULT_TURN_SPEED = 80

base_speed = DEFAULT_BASE_SPEED
turn_speed = DEFAULT_TURN_SPEED

MIN_SPEED = 40
MAX_SPEED = 300

# --------------------------------------------------
# 5. SIMULATION STATISTICS
# --------------------------------------------------

paused = False

collision_active = False
boundary_active = False
was_colliding = False

distance_travelled = 0.0
collision_count = 0
simulation_time = 0.0

# --------------------------------------------------
# 6. DISPLAY SETTINGS
# --------------------------------------------------

trajectory_visible = True
obstacles_visible = True

# --------------------------------------------------
# 7. OBSTACLES
# --------------------------------------------------

obstacles = [
    (250, 200, 28),
    (750, 200, 28),
    (250, 500, 28),
    (750, 500, 28),
    (500, 130, 28),
    (500, 570, 28)
]

# --------------------------------------------------
# 8. TRAJECTORY
# --------------------------------------------------

trajectory = [(int(robot_x), int(robot_y))]

trajectory_timer = 0
trajectory_interval = 0.05

# --------------------------------------------------
# 9. FONTS
# --------------------------------------------------

font = pygame.font.Font(None, 20)
title_font = pygame.font.Font(None, 28)
panel_font = pygame.font.Font(None, 23)
panel_title_font = pygame.font.Font(None, 27)

# --------------------------------------------------
# 10. DRAWING FUNCTIONS
# --------------------------------------------------

def draw_grid():

    screen.fill(BACKGROUND)

    for x in range(0, WIDTH + 1, GRID_SPACING):

        pygame.draw.line(
            screen,
            GRID_COLOR,
            (x, 0),
            (x, HEIGHT),
            1
        )

    for y in range(0, HEIGHT + 1, GRID_SPACING):

        pygame.draw.line(
            screen,
            GRID_COLOR,
            (0, y),
            (WIDTH, y),
            1
        )


def draw_axes():

    pygame.draw.line(
        screen,
        AXIS_COLOR,
        (0, CENTER_Y),
        (WIDTH, CENTER_Y),
        2
    )

    pygame.draw.line(
        screen,
        AXIS_COLOR,
        (CENTER_X, 0),
        (CENTER_X, HEIGHT),
        2
    )


def draw_coordinate_labels():

    for x in range(0, WIDTH + 1, 100):

        coordinate_x = x - CENTER_X

        if coordinate_x != 0:

            label = font.render(
                str(coordinate_x),
                True,
                TEXT_COLOR
            )

            screen.blit(label, (x + 4, CENTER_Y + 7))

    for y in range(0, HEIGHT + 1, 100):

        coordinate_y = CENTER_Y - y

        if coordinate_y != 0:

            label = font.render(
                str(coordinate_y),
                True,
                TEXT_COLOR
            )

            screen.blit(label, (CENTER_X + 7, y + 4))

    origin_label = font.render(
        "(0, 0)",
        True,
        ORIGIN_COLOR
    )

    screen.blit(origin_label, (CENTER_X + 10, CENTER_Y + 10))


def draw_markers():

    pygame.draw.circle(
        screen,
        ORIGIN_COLOR,
        (15, 15),
        6
    )

    pygame.draw.circle(
        screen,
        ORIGIN_COLOR,
        (CENTER_X, CENTER_Y),
        5
    )


def draw_title():

    title = title_font.render(
        "2D Differential Drive Robot Simulator",
        True,
        TEXT_COLOR
    )

    screen.blit(title, (20, 20))


def draw_controls():

    controls = [
        "W: Move forward",
        "S: Move backward",
        "A: Turn left",
        "D: Turn right",
        "C: Clear trajectory",
        "T: Show / hide trajectory",
        "O: Show / hide obstacles",
        "R: Reset simulation",
        "SPACE: Pause / Resume",
        "+ / -: Change speed"
    ]

    for index, control in enumerate(controls):

        label = font.render(
            control,
            True,
            TEXT_COLOR
        )

        screen.blit(
            label,
            (20, 65 + index * 22)
        )


def draw_status_indicator():

    status_rect = pygame.Rect(20, 300, 230, 35)

    pygame.draw.rect(
        screen,
        PANEL_COLOR,
        status_rect,
        border_radius=7
    )

    if paused:
        status = "SIMULATION PAUSED"
        status_color = PAUSED_COLOR

    elif collision_active or boundary_active:
        status = "MOVEMENT BLOCKED"
        status_color = COLLISION_COLOR

    else:
        status = "SIMULATION RUNNING"
        status_color = RUNNING_COLOR

    status_text = panel_font.render(
        status,
        True,
        status_color
    )

    screen.blit(status_text, (32, 308))


def draw_trajectory():

    if trajectory_visible and len(trajectory) > 1:

        pygame.draw.lines(
            screen,
            TRAJECTORY_COLOR,
            False,
            trajectory,
            3
        )


def draw_obstacles():

    if not obstacles_visible:
        return

    for obstacle_x, obstacle_y, radius in obstacles:

        pygame.draw.circle(
            screen,
            OBSTACLE_COLOR,
            (obstacle_x, obstacle_y),
            radius
        )

        pygame.draw.circle(
            screen,
            OBSTACLE_BORDER,
            (obstacle_x, obstacle_y),
            radius,
            2
        )

        pygame.draw.circle(
            screen,
            OBSTACLE_CENTER,
            (obstacle_x, obstacle_y),
            6
        )


def get_robot_corners(x, y, angle):

    forward_x = math.cos(angle)
    forward_y = -math.sin(angle)

    side_x = math.sin(angle)
    side_y = math.cos(angle)

    corners = []

    for length_sign in (-1, 1):

        for width_sign in (-1, 1):

            corner_x = (
                x
                + length_sign * HALF_LENGTH * forward_x
                + width_sign * HALF_WIDTH * side_x
            )

            corner_y = (
                y
                + length_sign * HALF_LENGTH * forward_y
                + width_sign * HALF_WIDTH * side_y
            )

            corners.append((corner_x, corner_y))

    return corners


def draw_robot():

    robot_surface = pygame.Surface(
        (190, 140),
        pygame.SRCALPHA
    )

    # LEFT WHEEL
    pygame.draw.rect(
        robot_surface,
        WHEEL_COLOR,
        (0, 40, 30, 60)
    )

    # RIGHT WHEEL
    pygame.draw.rect(
        robot_surface,
        WHEEL_COLOR,
        (160, 40, 30, 60)
    )

    # ROBOT BODY
    pygame.draw.rect(
        robot_surface,
        ROBOT_COLOR,
        (35, 25, 120, 90),
        border_radius=12
    )

    # LEFT WHEEL CENTRE
    pygame.draw.circle(
        robot_surface,
        WHEEL_DETAIL,
        (15, 70),
        7
    )

    # RIGHT WHEEL CENTRE
    pygame.draw.circle(
        robot_surface,
        WHEEL_DETAIL,
        (175, 70),
        7
    )

    # FRONT DIRECTION INDICATOR
    pygame.draw.polygon(
        robot_surface,
        FRONT_MARKER_COLOR,
        [
            (95, 5),
            (83, 20),
            (107, 20)
        ]
    )

    rotation_degrees = math.degrees(robot_angle) - 90

    rotated_robot = pygame.transform.rotate(
        robot_surface,
        rotation_degrees
    )

    robot_rect = rotated_robot.get_rect(
        center=(int(robot_x), int(robot_y))
    )

    screen.blit(rotated_robot, robot_rect)


def draw_telemetry():

    world_x = robot_x - CENTER_X
    world_y = CENTER_Y - robot_y

    heading_degrees = math.degrees(robot_angle) % 360

    minutes = int(simulation_time // 60)
    seconds = simulation_time % 60

    panel_rect = pygame.Rect(730, 20, 250, 390)

    pygame.draw.rect(
        screen,
        PANEL_COLOR,
        panel_rect,
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        PANEL_BORDER,
        panel_rect,
        width=2,
        border_radius=10
    )

    panel_title = panel_title_font.render(
        "ROBOT TELEMETRY",
        True,
        PANEL_TITLE_COLOR
    )

    screen.blit(panel_title, (748, 32))

    status = "PAUSED" if paused else "RUNNING"

    information = [
        f"Status: {status}",
        f"Speed: {base_speed} px/s",
        f"Left wheel: {left_wheel_speed:.1f} px/s",
        f"Right wheel: {right_wheel_speed:.1f} px/s",
        f"Linear velocity: {linear_velocity:.1f} px/s",
        f"Angular velocity: {angular_velocity:.2f} rad/s",
        f"Heading: {heading_degrees:.1f} deg",
        f"Position X: {world_x:.1f} px",
        f"Position Y: {world_y:.1f} px",
        "----------------------",
        f"Distance: {distance_travelled:.1f} px",
        f"Collisions: {collision_count}",
        f"Time: {minutes:02d}:{seconds:05.2f}"
    ]

    for index, line in enumerate(information):

        color = PAUSED_COLOR if index == 0 and paused else TEXT_COLOR

        text = panel_font.render(
            line,
            True,
            color
        )

        screen.blit(
            text,
            (748, 65 + index * 25)
        )


def draw_collision_message():

    if boundary_active:

        message = title_font.render(
            "BOUNDARY! Movement blocked.",
            True,
            COLLISION_COLOR
        )

        screen.blit(message, (20, 350))

    elif collision_active:

        message = title_font.render(
            "OBSTACLE! Movement blocked.",
            True,
            COLLISION_COLOR
        )

        screen.blit(message, (20, 350))


def draw_pause_message():

    if paused:

        message = title_font.render(
            "SIMULATION PAUSED",
            True,
            PAUSED_COLOR
        )

        screen.blit(
            message,
            (
                WIDTH // 2 - message.get_width() // 2,
                HEIGHT - 45
            )
        )


# --------------------------------------------------
# 11. COLLISION DETECTION
# --------------------------------------------------

def check_obstacle_collision(x, y, angle):

    forward_x = math.cos(angle)
    forward_y = -math.sin(angle)

    side_x = math.sin(angle)
    side_y = math.cos(angle)

    for obstacle_x, obstacle_y, radius in obstacles:

        dx = obstacle_x - x
        dy = obstacle_y - y

        local_x = dx * forward_x + dy * forward_y
        local_y = dx * side_x + dy * side_y

        closest_x = max(
            -HALF_LENGTH,
            min(HALF_LENGTH, local_x)
        )

        closest_y = max(
            -HALF_WIDTH,
            min(HALF_WIDTH, local_y)
        )

        distance = math.hypot(
            local_x - closest_x,
            local_y - closest_y
        )

        if distance < radius:
            return True

    return False


def check_boundary_collision(x, y, angle):

    corners = get_robot_corners(x, y, angle)

    for corner_x, corner_y in corners:

        if (
            corner_x < 0
            or corner_x > WIDTH
            or corner_y < 0
            or corner_y > HEIGHT
        ):
            return True

    return False


def check_pose_collision(x, y, angle):

    if check_boundary_collision(x, y, angle):
        return "boundary"

    if check_obstacle_collision(x, y, angle):
        return "obstacle"

    return None


# --------------------------------------------------
# 12. RESET FUNCTION
# --------------------------------------------------

def reset_simulation():

    global robot_x, robot_y, robot_angle
    global base_speed, turn_speed
    global paused, collision_active
    global boundary_active, was_colliding
    global trajectory_timer
    global distance_travelled, collision_count
    global simulation_time
    global left_wheel_speed, right_wheel_speed
    global linear_velocity, angular_velocity

    robot_x = START_X
    robot_y = START_Y
    robot_angle = START_ANGLE

    base_speed = DEFAULT_BASE_SPEED
    turn_speed = DEFAULT_TURN_SPEED

    paused = False
    collision_active = False
    boundary_active = False
    was_colliding = False

    distance_travelled = 0.0
    collision_count = 0
    simulation_time = 0.0

    trajectory.clear()
    trajectory.append((int(robot_x), int(robot_y)))

    trajectory_timer = 0

    left_wheel_speed = 0
    right_wheel_speed = 0
    linear_velocity = 0
    angular_velocity = 0


# --------------------------------------------------
# 13. INITIAL VELOCITIES
# --------------------------------------------------

left_wheel_speed = 0
right_wheel_speed = 0

linear_velocity = 0
angular_velocity = 0


# --------------------------------------------------
# 14. MAIN GAME LOOP
# --------------------------------------------------

running = True

while running:

    delta_time = clock.tick(60) / 1000

    collision_active = False
    boundary_active = False

    # --------------------------------------------------
    # HANDLE EVENTS
    # --------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_c:

                trajectory.clear()

                trajectory.append(
                    (int(robot_x), int(robot_y))
                )

                trajectory_timer = 0

            elif event.key == pygame.K_t:

                trajectory_visible = not trajectory_visible

            elif event.key == pygame.K_o:

                obstacles_visible = not obstacles_visible

            elif event.key == pygame.K_r:

                reset_simulation()

            elif event.key == pygame.K_SPACE:

                paused = not paused

            elif event.key in (
                pygame.K_EQUALS,
                pygame.K_PLUS,
                pygame.K_KP_PLUS
            ):

                base_speed = min(
                    base_speed + 20,
                    MAX_SPEED
                )

                turn_speed = base_speed * (2 / 3)

            elif event.key in (
                pygame.K_MINUS,
                pygame.K_KP_MINUS
            ):

                base_speed = max(
                    base_speed - 20,
                    MIN_SPEED
                )

                turn_speed = base_speed * (2 / 3)

    # --------------------------------------------------
    # KEYBOARD MOVEMENT
    # --------------------------------------------------

    keys = pygame.key.get_pressed()

    left_wheel_speed = 0
    right_wheel_speed = 0

    if not paused:

        if keys[pygame.K_w]:
            left_wheel_speed += base_speed
            right_wheel_speed += base_speed

        if keys[pygame.K_s]:
            left_wheel_speed -= base_speed
            right_wheel_speed -= base_speed

        if keys[pygame.K_a]:
            left_wheel_speed -= turn_speed
            right_wheel_speed += turn_speed

        if keys[pygame.K_d]:
            left_wheel_speed += turn_speed
            right_wheel_speed -= turn_speed

    # --------------------------------------------------
    # DIFFERENTIAL DRIVE KINEMATICS
    # --------------------------------------------------

    linear_velocity = (
        left_wheel_speed + right_wheel_speed
    ) / 2

    angular_velocity = (
        right_wheel_speed - left_wheel_speed
    ) / wheel_base

    if not paused:

        simulation_time += delta_time

        proposed_x = robot_x + (
            linear_velocity
            * math.cos(robot_angle)
            * delta_time
        )

        proposed_y = robot_y - (
            linear_velocity
            * math.sin(robot_angle)
            * delta_time
        )

        proposed_angle = (
            robot_angle + angular_velocity * delta_time
        ) % (2 * math.pi)

        collision_type = check_pose_collision(
            proposed_x,
            proposed_y,
            proposed_angle
        )

        if collision_type is not None:

            if collision_type == "boundary":
                boundary_active = True
            else:
                collision_active = True

            if not was_colliding:
                collision_count += 1

            was_colliding = True

        else:

            movement_distance = math.hypot(
                proposed_x - robot_x,
                proposed_y - robot_y
            )

            distance_travelled += movement_distance

            robot_x = proposed_x
            robot_y = proposed_y
            robot_angle = proposed_angle

            was_colliding = False

        # Update trajectory even when hidden
        trajectory_timer += delta_time

        if trajectory_timer >= trajectory_interval:

            trajectory.append(
                (int(robot_x), int(robot_y))
            )

            trajectory_timer = 0

            if len(trajectory) > 5000:
                trajectory.pop(0)

    # --------------------------------------------------
    # DRAW SIMULATION
    # --------------------------------------------------

    draw_grid()
    draw_axes()
    draw_coordinate_labels()
    draw_markers()
    draw_trajectory()
    draw_obstacles()
    draw_title()
    draw_controls()
    draw_status_indicator()
    draw_robot()
    draw_telemetry()
    draw_collision_message()
    draw_pause_message()

    pygame.display.flip()


# --------------------------------------------------
# 15. CLOSE PYGAME
# --------------------------------------------------

pygame.quit()

