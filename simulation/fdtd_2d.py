import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation



def simulate_2D(Lx=10, Ly=10, dx=0.02, dy=0.02, c=343, simulation_time=0.1, receiver_distance=2):


# # Number of grid-points

    Nx=int(Lx/dx)
    Ny=int(Ly/dy)

    # lambda and timestep

    lambda_cfl = 0.7

    dt = lambda_cfl * dx / c

    # init

    p_prev = np.zeros((Nx, Ny))
    p_curr = np.zeros((Nx, Ny))
    p_next = np.zeros((Nx, Ny))

    num_steps = int(simulation_time/dt)

    source_x=Nx//2
    source_y=Ny//2
    receiver_x=Nx//2 + int(receiver_distance/dx)
    receiver_y=Ny//2

    receiver_signal=[0]*num_steps

    # signal

    n0=30
    sigma=10

    source_signal=np.exp(-(np.arange(num_steps)-n0)**2/(2*sigma**2)) # using gaussian pulse as source signal

    frames=[]
    for n in range (num_steps):
        # update equation
        p_next[1:-1,1:-1]=2*p_curr[1:-1, 1:-1]-p_prev[1:-1,1:-1]+lambda_cfl**2*(p_curr[2:,1:-1]+p_curr[:-2,1:-1]+p_curr[1:-1,2:]+p_curr[1:-1,:-2]-4*p_curr[1:-1,1:-1])
        # source
        p_next[source_x,source_y]=source_signal[n]
        # receiver
        receiver_signal[n]=p_next[receiver_x,receiver_y]
        p_prev,p_curr,p_next=p_curr,p_next,p_prev
        if n%5==0:
            frames.append(p_curr.copy())
    

    distance = 2.0
    t_theory = distance / c
    receiver_signal=np.array(receiver_signal)
    peak_index=np.argmax(receiver_signal)
    t_measured=peak_index*dt

    return receiver_signal, frames, peak_index, t_measured, t_theory

if __name__ == "__main__":
        
    # room parameters

    Lx=10   # plane width in meters
    Ly=10   # plane height in meters

    # physical parameters

    c=343   # speed of sound in m/s

    # grid parameters in x and y

    dx_vals=[round(x, 3) for x in np.arange(0.1, 0.001, -0.01)]
    

    simulation_time= 0.1 # seconds
    receiver_distance = 2 # fix distance of 2 meters across dx values
    receiver_signal, frames, peak_index, t_measured, t_theory,error={}, {}, {}, {}, {},[]
    for dx in dx_vals : 
        dy=dx
        print(f"Simulating for dx = {dx}, dy = {dy}")
        r_s, f, pi, t_m, t_t = simulate_2D(Lx, Ly, dx, dy, c, simulation_time, receiver_distance)
        receiver_signal[dx]=r_s
        frames[dx]=f
        peak_index[dx]=pi
        t_measured[dx]=t_m
        t_theory[dx]=t_t
        error.append(abs(t_measured[dx]-t_theory[dx]))
        with open(f"outputs/results/receiver_signal_{dx}.txt", "w") as f:
            f.write("Peak index: {}\n".format(peak_index[dx]))
            f.write("Measured arrival time: {}\n".format(t_measured[dx]))
            f.write("Arrival error: {}\n".format(error[dx]))
    plt.figure(figsize=(10,4))
    plt.plot(dx_vals,error)
    plt.title("error vs dx")
    plt.xlabel("dx")
    plt.ylabel("error")
    plt.grid(True)
    plt.savefig(f"outputs/figures/error_vs_dx.png", dpi=300, bbox_inches="tight")
        

# # plot receiver signal

# plt.figure(figsize=(10,4))
# plt.plot(receiver_signal)
# plt.title("Receiver signal")
# plt.xlabel(f"Time step for dx= {dx}")
# plt.ylabel("Pressure")
# plt.grid(True)
# plt.savefig(f"outputs/figures/receiver_signal_{dx}.png", dpi=300, bbox_inches="tight")
# # plt.show()

# # animate pressure field

# fig, ax=plt.subplots(figsize=(6,6))

# im= ax.imshow(
#     frames[0],
#     cmap="seismic",
#     origin="lower",
#     vmin=-0.2,
#     vmax=0.2
# )

# ax.set_title(f"Pressure Field for dx= {dx}")

# def update(frame):
#     im.set_array(frame)
#     return [im]

# ani= animation.FuncAnimation(
#     fig,
#     update,
#     frames=frames,
#     interval=50,
#     blit=True
# )

# ani.save(f"outputs/animations/pressure_field_{dx}.mp4", writer="ffmpeg", fps=30)

# # plt.show()