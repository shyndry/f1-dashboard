import fastf1
import os

def setup_cache(percorso):
    '''Enable the FastF1 cache'''
    os.makedirs(percorso, exist_ok=True)
    fastf1.Cache.configure(cache_dir=percorso, force_renew=False)


def load_session(anno, gp, tipo):
    '''Load a session by year, Grand Prix and session type'''
    sessione = fastf1.get_session(anno, gp, tipo)
    sessione.load()
    return sessione


def load_schedule(anno):
    '''Return the schedule for the selected year, excluding pre-season testing.'''
    return fastf1.get_event_schedule(anno, include_testing = False)