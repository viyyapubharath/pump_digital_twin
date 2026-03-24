import matplotlib.pyplot as plt

plt.ion()

# Create figure ONLY ONCE
fig, axes = plt.subplots(2, 2)

def four_graph(df):

    # Clear each subplot instead of full figure
    for ax in axes.flat:
        ax.clear()

    x = df["Temperature"]
    y = df["Pressure"]
    z = df["Vibration"]

    # Plot graphs
    axes[0,0].plot(x, y)
    axes[0,0].set_title("Temp vs Pressure")

    axes[0,1].plot(y, z)
    axes[0,1].set_title("Pressure vs Vibration")

    axes[1,0].plot(x, z)
    axes[1,0].set_title("Temp vs Vibration")

    axes[1,1].plot(df.index, x)
    axes[1,1].set_title("Temperature Trend")

    plt.tight_layout()

    plt.draw()       # 🔥 IMPORTANT
    plt.pause(0.5)   # 🔥 increase time