import matplotlib.pyplot as plt

def plot_lap_times(giri_piloti, titolo):
    '''Plot the lap times of one or more drivers on the same chart'''
    fig, ax = plt.subplots()
    for nome, pilota in giri_piloti.items():
        if pilota.empty:
            continue
        ax.scatter(pilota["LapNumber"], pilota["LapTimeSec"], label = nome)

    ax.set_title(titolo)
    ax.set_xlabel("Lap")
    ax.set_ylabel("Lap time (s)")
    ax.legend()
    return fig


def plot_stints(giri):
    '''Plot the laps of a single driver, with one colour per stint'''
    fig, ax = plt.subplots()
    stints = giri["Stint"].dropna().unique()
    for s in stints:
        pilota_stint = giri[giri["Stint"] == s]
        ax.scatter(pilota_stint["LapNumber"], pilota_stint["LapTimeSec"], label = f"Stint {int(s)} - {pilota_stint['Compound'].iloc[0]}")

    ax.set_title(f"Stints – {giri['Driver'].iloc[0]}")
    ax.set_xlabel("Lap")
    ax.set_ylabel("Lap time (s)")
    ax.legend()
    return fig


def plot_speed_trace(telemetrie_piloti):
    '''Plot each driver's speed against distance travelled'''
    fig, ax = plt.subplots()
    for pilota, telemetria in telemetrie_piloti.items():
        ax.plot(telemetria['Distance'], telemetria['Speed'], label=pilota)
    ax.set_title("Fastest lap speed comparison")
    ax.set_xlabel("Distance (m)")
    ax.set_ylabel("Speed (km/h)")
    ax.legend()
    return fig

def plot_throttle_trace(telemetrie_piloti):
    fig, ax = plt.subplots()
    for pilota, telemetria in telemetrie_piloti.items():
        ax.plot(telemetria['Distance'], telemetria['Throttle'], label = pilota)
    ax.set_title("Throttle comparison")
    ax.set_xlabel("Distance (m)")
    ax.set_ylabel("Throttle (%)")
    ax.legend()
    return fig

def plot_brake_trace(telemetrie_piloti):
    fig, ax = plt.subplots()
    for pilota, telemetria in telemetrie_piloti.items():
        ax.step(telemetria['Distance'], telemetria['Brake'], label = pilota)
    ax.set_title("Brake comparison")
    ax.set_xlabel("Distance (m)")
    ax.set_ylabel("Brake (0 = off, 1 = on)")
    ax.legend()
    return fig