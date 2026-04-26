import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from mpl_toolkits import mplot3d
from matplotlib.animation import FuncAnimation

earth_radius = 6371     #km
earth_mu = 3.984e5      #km^3 / s^2
initial_altitude = float(input("enter initial altitude in km: "))
initial_velocity = float(input("enter initial tangential velocity in km/s: "))  #5.919 for circular orbit


def plot(r):
    fig = plt.figure()
    axes = fig.add_subplot(111, projection='3d')
    x , y, z = r.y[:3]
    orbit, = axes.plot([], [],[] , color = "black")
    satellite, = axes.plot([x[0]], [y[0]], [z[0]], 'ro')

    def update_data(frame):
        tail_length = 200
        starting_index = max(0, frame-tail_length)
        orbit.set_data(x[starting_index:frame+1], y[starting_index:frame+1])
        orbit.set_3d_properties(z[starting_index:frame+1])

        satellite.set_data([x[frame]], [y[frame]])
        satellite.set_3d_properties(z[frame])
        return satellite, orbit

    step = 100
    frames = range(0, len(x), step)
    animation = FuncAnimation(fig, func=update_data, frames=frames, interval=10)

    limit = 20000
    axes.set_xlim(-limit, limit)
    axes.set_ylim(-limit, limit)
    axes.set_zlim(-limit, limit)
    axes.set_box_aspect([1, 1, 1])

    #plotting the earth
    R = earth_radius
    theta = np.linspace(0,np.pi, 30)
    phi = np.linspace(0, 2*np.pi, 30)
    THETA, PHI = np.meshgrid(theta, phi)
    X = R * np.sin(THETA) * np.cos(PHI)
    Y = R * np.sin(THETA) * np.sin(PHI)
    Z = R * np.cos(THETA)
    axes.plot_surface(X, Y, Z, color = "blue")
    plt.show()


def diff_eq(t, y,):
    rx, ry, rz, vx, vy, vz = y
    r = np.array([rx, ry, rz])
    norm_r = np.linalg.norm(r)

    ax, ay, az = -r * earth_mu / norm_r ** 3

    return [vx, vy, vz, ax, ay, az]


def hit_ground(t, y):
    rx, ry, rz = y[:3]
    r = np.sqrt(rx**2 + ry**2 + rz**2)
    return r - earth_radius


hit_ground.terminal = True
hit_ground.direction = -1


if __name__ == "__main__":
    r_mag = earth_radius+initial_altitude
    v_mag = initial_velocity
    r0 = [r_mag, 0, 0]
    v0 = [0, v_mag, 0]
    y0 = r0 + v0
    t_span = (0,500*60)
    sol = solve_ivp(diff_eq, t_span,
                    y0,
                    method = 'BDF',
                    t_eval = np.linspace( t_span[0], t_span[1], 2000),
                    events=hit_ground,
                    dense_output=True)
    if sol.t_events[0].size > 0:
        print("Satellite crashed")
    plot(sol)


