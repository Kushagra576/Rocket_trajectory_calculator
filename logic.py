import math


def calculate_trajectory(launch_angle, launch_speed, gravity, time_step):
    """
    Calculate the rocket trajectory over time.

    Uses initial speed, launch angle, gravity, and time step
    to simulate motion until the rocket reaches the ground.

    Args:
        launch_angle: Angle of launch in degrees
        launch_speed: Initial speed of the rocket
        gravity: Gravity value (m/s^2)
        time_step: Time interval for simulation

    Returns:
        x_values: list of horizontal positions
        y_values: list of vertical positions
    """
    x = 0
    y = 0

    vx = initial_hori_velo(launch_speed, launch_angle)
    vy = initial_vert_velo(launch_speed, launch_angle)

    if abs(vx) < 1e-6:
        vx = 0

    x_values = [x]
    y_values = [y]

    while y >= 0:
        vy = vertical_velocity(vy, time_step, gravity)
        y = vertical_pos_update(y, vy, time_step)
        x = horizontal_pos_update(x, time_step, vx)

        if y >= 0:
            x_values.append(x)
            y_values.append(y)

    return x_values, y_values


def acceleration(gravity):
    """
    Convert gravity into downward acceleration.

    Args:
        gravity: Gravity value

    Returns:
        Negative gravity value
    """
    return -abs(gravity)


def vertical_velocity(current_velocity, time_step, gravity):
    """
    Calculate updated vertical velocity.

    Args:
        current_velocity: Current vertical velocity
        time_step: Time interval
        gravity: Gravity value

    Returns:
        New vertical velocity
    """
    vert_acc = acceleration(gravity)
    new_velocity = current_velocity + vert_acc * time_step
    return new_velocity


def vertical_pos_update(current_vertical_pos, current_velocity, time_step):
    """
    Update vertical position based on velocity.

    Args:
        current_vertical_pos: Current vertical position
        current_velocity: Current vertical velocity
        time_step: Time interval

    Returns:
        New vertical position
    """
    position = current_vertical_pos + current_velocity * time_step
    return position


def horizontal_pos_update(current_horizontal_pos, time_steps, hori_velo):
    """
    Update horizontal position based on velocity.

    Args:
        current_horizontal_pos: Current horizontal position
        time_steps: Time interval
        hori_velo: Horizontal velocity

    Returns:
        New horizontal position
    """
    position = current_horizontal_pos + hori_velo * time_steps
    return position


def initial_vert_velo(launch_speed, launch_angle):
    """
    Calculate initial vertical velocity.

    Args:
        launch_speed: Initial speed
        launch_angle: Launch angle in degrees

    Returns:
        Vertical velocity component
    """
    starting_vert_velo = launch_speed * math.sin(math.radians(launch_angle))
    return starting_vert_velo
    

def initial_hori_velo(launch_speed, launch_angle):
    """
    Calculate initial horizontal velocity.

    Args:
        launch_speed: Initial speed
        launch_angle: Launch angle in degrees

    Returns:
        Horizontal velocity component
    """
    starting_hori_velo = launch_speed * math.cos(math.radians(launch_angle))
    return starting_hori_velo


# Formula: y = v0 * t * sin(theta) - (1/2) * g * t^2