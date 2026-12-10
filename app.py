import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from src.data_loader import setup_cache, load_session, load_schedule
from src.analysis import get_driver_laps, only_accurate, filter_lap_range, filter_compounds, summarize_stints, get_fastest_lap
from src.plots import plot_lap_times, plot_stints, plot_speed_trace, plot_throttle_trace, plot_brake_trace
from fastf1.exceptions import DataNotLoadedError
from datetime import date, datetime, timezone

setup_cache("data/cache")

@st.cache_resource(ttl=3600, show_spinner="Loading session...")
def carica_sessione_cache(anno, gp, tipo):
    return load_session(anno, gp, tipo)

@st.cache_data(ttl=3600, show_spinner="Loading schedule...")
def carica_calendario_cache(anno):
    return load_schedule(anno)

st.title("F1 Dashboard")
st.caption("by Andrea Wloch")

anno = st.selectbox("Year", list(range(2018, date.today().year + 1)))

try:
    calendario = carica_calendario_cache(anno)
    if calendario.empty:
        st.warning("No events found for the selected year")
        st.stop()
except ValueError:
    st.error("Could not load the schedule")
    st.stop()

gp = st.selectbox("Grand Prix", calendario['EventName'])

maschera = calendario['EventName'] == gp
evento = calendario[maschera].iloc[0]
sessioni_disponibili = evento[['Session1', 'Session2', 'Session3', 'Session4', 'Session5']].dropna()

tipo = st.selectbox("Session", sessioni_disponibili)
data_sessione = evento.get_session_date(tipo, utc=True)
ora_utc = datetime.now(timezone.utc).replace(tzinfo=None)

accurate = st.checkbox("Show accurate laps only")

try:
    if pd.isna(data_sessione):
        st.warning("Session date not available in the schedule")
        st.stop()
    if data_sessione > ora_utc:
        st.warning("The selected session has not started yet")
        st.stop()
    sessione = carica_sessione_cache(anno, gp, tipo)
    if sessione.laps.empty:
        st.warning("No laps available for the selected session")
        st.stop()
    piloti_disponibili = sessione.laps['Driver'].unique()
    mostra_telemetria = st.checkbox("Compare telemetry between two drivers")
    if mostra_telemetria:
        st.header("Fastest lap telemetry")
        st.caption("The comparison uses each driver's fastest lap of the session and ignores the lap range, compound and accurate-lap filters below.")
        piloti_telemetria = st.multiselect("Drivers for telemetry", piloti_disponibili)
        if len(piloti_telemetria) != 2:
            st.warning("Select exactly two drivers to compare")
        else:
            telemetrie_piloti = {}
            giri_veloci_piloti = {}
            for pilota_telemetria in piloti_telemetria:
                giri_telemetria = get_driver_laps(sessione, pilota_telemetria)
                giro_veloce = get_fastest_lap(giri_telemetria)
                if giro_veloce is None:
                    st.warning(f"No valid fastest lap for {pilota_telemetria}")
                else:
                    try:
                        telemetria = giro_veloce.get_car_data().add_distance()
                    except DataNotLoadedError:
                        st.error(f"Telemetry not available for {pilota_telemetria}")
                    else:
                        if telemetria.empty:
                            st.warning(f"Empty telemetry data for {pilota_telemetria}")
                        else:
                            telemetrie_piloti[pilota_telemetria] = telemetria
                            giri_veloci_piloti[pilota_telemetria] = giro_veloce
            if len(telemetrie_piloti) == 2:
                for pilota, giro in giri_veloci_piloti.items():
                    tempo_giro = giro['LapTime'].total_seconds()
                    st.write(f"{pilota} — Lap {int(giro['LapNumber'])} — {tempo_giro:.3f} s")
                fig = plot_speed_trace(telemetrie_piloti)
                st.pyplot(fig)
                plt.close(fig)
                fig = plot_throttle_trace(telemetrie_piloti)
                st.pyplot(fig)
                plt.close(fig)
                fig = plot_brake_trace(telemetrie_piloti)
                st.pyplot(fig)
                plt.close(fig)
            else:
                st.warning("Comparison unavailable: valid data is needed for both drivers")

        
    piloti = st.multiselect("Drivers", piloti_disponibili)
    if not piloti:
        st.warning("Select at least one driver")
        st.stop()
    primo_giro = int(sessione.laps['LapNumber'].min())
    ultimo_giro = int(sessione.laps['LapNumber'].max())
    giro_inizio, giro_fine = st.slider(
        "Lap range",
        min_value=primo_giro,
        max_value=ultimo_giro,
        value=(primo_giro, ultimo_giro)
    )
    mescole_disponibili = sessione.laps['Compound'].unique()
    mescole_selezionate = st.multiselect("Compounds", mescole_disponibili, default = mescole_disponibili)
    if not mescole_selezionate:
        st.warning("Select at least one compound")
        st.stop()
    giri_piloti = {}
    for pilota in piloti:
        giri = get_driver_laps(sessione, pilota)
        giri = filter_lap_range(giri, giro_inizio, giro_fine)
        giri = filter_compounds(giri, mescole_selezionate)
        if accurate:
            giri = only_accurate(giri)
        giri_piloti[pilota] = giri
except DataNotLoadedError:
    st.error("Could not load data for the selected session")
    st.stop()

if all(giri.empty for giri in giri_piloti.values()):
    st.warning("No laps match the selected filters")
    st.stop()

piloti_con_giri = []

for pilota, giri in giri_piloti.items():
    if not giri.empty:
        piloti_con_giri.append(pilota)

nomi_piloti = ", ".join(piloti_con_giri)

fig = plot_lap_times(giri_piloti, f"Lap time comparison: {nomi_piloti} – {gp} {anno}")
st.pyplot(fig)
plt.close(fig)

for pilota, giri in giri_piloti.items():
    st.subheader(pilota)
    if giri.empty:
        st.warning(f"No laps for {pilota} with the selected filters")
        continue
  
    col1, col2, col3 = st.columns(3)
    tempi_validi = giri['LapTimeSec'].dropna()
    if tempi_validi.empty:
        col1.metric("Best lap", "N/A")
    else:
        miglior_tempo = tempi_validi.min()
        col1.metric("Best lap", f"{miglior_tempo:.3f} s")
    numero_giri = len(giri)
    col2.metric("Laps counted", numero_giri)
    if tempi_validi.empty:
        col3.metric("Median lap time", "N/A")
    else:
        tempo_mediano = tempi_validi.median()
        col3.metric("Median lap time", f"{tempo_mediano:.3f} s")

    tabella_export = giri[['LapNumber', 'LapTimeSec', 'Compound', 'Stint', 'TyreLife']]
    st.dataframe(tabella_export)
    csv_dati = tabella_export.to_csv(index=False)
    nome_file = f"{pilota}_{gp}_{anno}_{tipo}.csv"
    st.download_button(label = "Download CSV", data = csv_dati, file_name = nome_file, mime = "text/csv")

    st.write("Stint summary (filtered laps)")
    riepilogo_stint = summarize_stints(giri)
    st.dataframe(riepilogo_stint)

    fig = plot_stints(giri)
    st.pyplot(fig)
    plt.close(fig)