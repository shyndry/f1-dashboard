import pandas as pd

def get_driver_laps(sessione, pilota):
    '''Return the laps of the given driver'''
    giri = sessione.laps
    driver = giri.pick_drivers(pilota).copy()
    driver["LapTimeSec"] = driver["LapTime"].dt.total_seconds()
    return driver


def only_accurate(giri):
    '''Keep only the laps where IsAccurate is True'''
    driver_acc = giri[giri["IsAccurate"]].copy()
    return driver_acc


def filter_lap_range(giri, giro_inizio, giro_fine):
    '''Return a copy of the laps within the range, bounds included'''
    maschera = giri['LapNumber'].between(giro_inizio, giro_fine)
    return giri[maschera].copy()


def filter_compounds(giri, mescole_selezionate):
    '''Return a copy of the laps with the selected compounds'''
    maschera_mescole = giri['Compound'].isin(mescole_selezionate)
    return giri[maschera_mescole].copy()


def summarize_stints(giri):
    '''Summarise the stints of the given laps, for a single driver.'''
    gruppi = giri.groupby('Stint')
    primi_giri = gruppi['LapNumber'].min()
    ultimi_giri = gruppi['LapNumber'].max()
    numero_giri = gruppi.size()
    mescole = gruppi['Compound'].first()
    riepilogo = pd.DataFrame({'Compound': mescole, 'FirstLap': primi_giri, 'LastLap': ultimi_giri, 'LapCount': numero_giri })
    riepilogo = riepilogo.reset_index()
    return riepilogo


def get_fastest_lap(giri):
    '''Return the fastest valid lap, or None if not available.'''
    return giri.pick_fastest()