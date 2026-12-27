"""The numbers of the map that more than one zone needs. West half; the east is the mirror x -> -1-x (blocks), x -> -x
(continuous points). `feet` = height a player stands at. Moving anything here moves gameplay: rerun validate.py."""

# floors (feet)
FALO, SHELF, RYNEK, KANAL, KRYPTA, BAZA, SPAWN = 76, 68, 64, 58, 48, 66, 71
GALLERY_LOW, GALLERY_HIGH, WRECK = 63, 67, 76
KILL_Y = 44

# lanes (inclusive block ranges)
FZ0, FZ1 = -52, -37            # Falochron
SZ0, SZ1 = -62, -53            # lower shelf
KZ0, KZ1 = 31, 56              # canal floor
F_AXIS, K_AXIS = -44.5, 43.5   # centre lines
MASS_X0, MASS_X1 = -99, -85    # city wall between base and market, full height, not enterable except the two passages
GATE_X = -100

# structures: centre of the block they stand on
SMALL_X, BIG_X = -49.5, -81.5
BELL = (-115.5, BAZA, 0.5)

# Falochron cover (x0, x1, z0, z1)
F_HOUSE = (-34, -26, -52, -42)        # tide-gauge house ruin, blocks the north half
F_BASTION_S = (-41, -17, -36, -30)    # the lane bulges south around it (deck on arches over the market)
F_SHED = (-68, -60, -47, -37)         # boat shed ruin, blocks the south half
F_BASTION_N = (-73, -55, -60, -53)    # the lane bulges north around it (deck over the shelf)
F_WINCH = (-85, -80, -52, -47)        # winch house stump next to the big lamp
F_NETS = (-14, -12, -43, -37)         # net rack in the middle arena
SHELF_RAMP_1 = (-18, -34)             # x of foot and head, z -56..-53
SHELF_RAMP_2 = (-76, -92)
SHELF_TUNNEL = (-68, -64)             # x range, shelf -> market under the lane
CRYPT_N = (-52, -48)                  # x range of the door in the shelf wall

# canal: walls that make the lane an S (x0, x1, z0, z1)
B1 = (-22, -17, 31, 45)               # north pier, top level with the market
B2 = (-40, -35, 41, 56)               # south barge, top level with the low gallery
B3 = (-56, -53, 31, 45)               # north, overturned hull
B4 = (-72, -69, 41, 56)               # south barge
B5 = (-88, -84, 31, 40)               # north, buttress tower of the city wall
ISLANDS = [(-28, -26, 43, 44), (-62, -60, 42, 43), (-14, -13, 42, 44)]    # 3 high, break the diagonals
CARGO = (-4, -1, 44, 56)              # pile under the wreck, on the centre line
QUAY_STAIR = (-60, -48)               # x of head (market) and foot (canal), z 26..30, landing to x -43
SLIDES = [(-40, -36), (-78, -74)]     # x ranges, z 19..30
CRYPT_S = (-72, -68)                  # x range of the door in the quay wall
PASSAGE_N = (-96, -92)                # x range: lane (z -36, 76) -> market (x -84, z -16..-12)
PASSAGE_S = (-96, -92)                # x range: canal (z 30, 58) -> market (x -84, z 18..22)
# houses south of the canal: name, x0, x1, gallery feet height
HOUSES = [('H1', -23, -8, 67), ('H2', -41, -24, 63), ('H3', -57, -42, 67), ('H4', -74, -58, 63), ('H5', -99, -75, 67)]

# market
CATHEDRAL = (-24, -1, -25, 18)
POOL = (-46.0, -3.0, 8.0)             # centre x, z, radius
GEYSERS = [((-46.5, 64, -25.5), (-44.5, 76, -42.5), 21), ((-74.5, 64, -28.0), (-74.0, 76, -43.0), 30)]    # vent, landing, apex
CAMPS = [('dzwoniak', (-55.5, 64, -20.5)), ('dzwoniak', (-55.5, 64, 14.5)), ('meduza', (-71.0, 64, -3.0))]

# paths of the lane axis, west end to the centre (continuous x, z)
TRACK_F = [(-108.5, -4), (-109.5, -14), (-111.5, -25), (-109, -38), (-104, -43.5), (-97, -44.5), (-89, -42), (-84, -40.2), (-78.5, -40.6),
           (-73, -47), (-69, -51), (-64, -52), (-59, -51), (-54, -49), (-49.5, -48.5), (-44, -46), (-38, -40), (-34, -36), (-29, -35.8),
           (-24, -36.5), (-19.5, -40.5), (-16, -45.6), (-11, -46), (-6, -45.4), (0, -45)]
TRACK_K = [(-108.5, 5), (-109.5, 14), (-111.5, 25), (-109, 37), (-104, 42.5), (-97, 43.5), (-91, 46), (-85.5, 48), (-78, 47.5), (-75, 41.5),
           (-71, 36.5), (-66, 37.5), (-64.5, 41), (-63, 46.5), (-60, 49.5), (-54.5, 50), (-49.5, 48), (-45, 43.5), (-42, 38), (-37.5, 36.3), (-32.5, 38),
           (-31.4, 41.5), (-31, 46.5), (-26, 50), (-20, 50.3), (-15, 50), (-10.5, 48), (-8, 43), (-4, 40.3), (0, 40)]
