"""Bulk masses only: what every other zone carves into or builds on. No detail here."""
from nkmap.layout import *
from nkmap.palette import P

NAME = 'ground'
BOUNDS = (-146, 32, -63, -1, 143, 73)
ORDER = 10


def build(w, rng):
    # breakwater and shelf
    w.fill(-112, 33, FZ0, -1, FALO - 1, FZ1, P['falo.body'])
    w.fill(-112, 33, SZ0, -1, SHELF - 1, SZ1, P['falo.body'])
    # market plate, canal bed, rock under the southern houses
    w.fill(-99, 33, -36, -1, RYNEK - 1, 30, 'stone')
    w.fill(-99, RYNEK - 1, -36, -1, RYNEK - 1, 30, P['rynek.floor'].block)
    w.fill(-99, 33, 31, -1, KANAL - 1, 56, 'tuff')
    w.fill(-99, 33, 57, -1, KANAL - 1, 73, 'tuff')
    w.fill(-99, 58, 30, -1, 62, 30, P['kanal.quay'])
    # city wall between base and market
    w.fill(MASS_X0, RYNEK, -36, MASS_X1, 83, 30, P['masa'])
    # base plate and the two gate yards
    w.fill(-137, 33, -53, -100, BAZA - 1, 57, 'blackstone')
    # invisible lids: nobody climbs the city wall or the roofs behind the canal houses
    w.fill(MASS_X0, 84, -36, MASS_X1, 111, -36, 'barrier')
    w.fill(MASS_X0, 84, 30, MASS_X1, 111, 30, 'barrier')
    w.fill(MASS_X1, 84, -36, MASS_X1, 111, 30, 'barrier')
    # biomes by columns
    w.biome(-168, -120, -1, 119, 'niskowoda:morze')
    w.biome(-146, -64, -1, 73, 'niskowoda:port')
    w.biome(-99, 30, -1, 73, 'niskowoda:kanal')
