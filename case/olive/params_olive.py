"""Sofle olive wood case: every dimension in one place (mm, case frame = the V20/V21 case frame, z = desk).

The case frame is the left half as seen from above. The right half is the exact mirror of every part
about x = MIRROR_X, so one set of numbers describes both halves.
"""

# ---- machining ---------------------------------------------------------------------------------------------------
TOOL_R = 1.6                # smallest end mill radius the design assumes: a 1/8" (3.175 mm) flat end mill.
                            # Every pocket corner that the tool cannot reach square has at least this radius.

# ---- vertical stack ------------------------------------------------------------------------------------------------
FLOOR_MIN = 3.0             # thinnest wood anywhere under a pocket (the battery pocket floor)
BAT_T = 6.2                 # 603040 LiPo envelope (6.0 nominal + 0.2)
BAT_GAP = 0.3               # battery top -> bottom of the hot-swap sockets
SOCKET_H = 1.85             # Kailh MX hot-swap socket below the PCB
PCB_BOT = FLOOR_MIN + BAT_T + BAT_GAP + SOCKET_H          # 11.35
PCB_T = 1.6
PCB_TOP = PCB_BOT + PCB_T                                 # 12.95
PLATE_T = 1.5               # MX clips want a 1.5 mm plate (aluminium or FR4)
PLATE_TOP = PCB_TOP + 5.0                                 # 17.95, MX standard: plate top 5.0 above the PCB top
PLATE_BOT = PLATE_TOP - PLATE_T                           # 16.45
STANDOFF_L = 8.0            # M2 female-female standoff, floor -> plate underside, passes through the d4.1 PCB holes
FLOOR_TOP = PLATE_BOT - STANDOFF_L                        # 8.45: main cavity floor
PIN_ROOM_MIN = 2.5 + 0.4    # trimmed THT pins (<= 2.5 under the PCB) + margin
LIP = 2.0                   # case wall top above the plate top: hides the plate edge, keycaps never reach it
WALL_TOP = PLATE_TOP + LIP                                # 19.95 -> finished stock thickness of the case board

# ---- plan view -----------------------------------------------------------------------------------------------------
GAP = 1.6                   # cavity -> PCB, plate and keycap footprints. >= TOOL_R so the cavity corners are cut round,
                            # and it leaves room for the wood to swell across the grain without pinching the plate
CAP = 18.2                  # keycap footprint used for the clearance (MX keycaps are 18.0..18.2 at the skirt)
WALL = 6.5                  # outer wall, thinnest point (solid olive, room for the 4 mm hood magnets)
OUTER_SMOOTH = 12.0         # concave corners of the outside are rounded to this radius (no deep notches, easy to sand)
MIRROR_X = 91.208           # right half = left half mirrored about this x (from the PCB transforms in pcbgeo.py)

# ---- pockets in the floor -------------------------------------------------------------------------------------------
BATTERY = (55.5, 43.2, 86.5, 84.2)      # 31 x 41 pocket for a 30 x 40 x 6 mm LiPo, between TH3/TH5 and TH4/TH6
PIN_RELIEF_D = 1.5                      # extra depth under the controller socket pins and the encoder lugs
PIN_RELIEFS = [(119.5, 78.5, 139.5, 112.5),   # controller sockets (both pin rows)
               (122.0, 40.0, 139.0, 54.5)]    # EC11 encoder lugs

# ---- standoffs and screws -------------------------------------------------------------------------------------------
STANDOFFS = ['TH3', 'TH4', 'TH5', 'TH6', 'TH7']
FLOOR_HOLE_D = 2.8          # M2 clearance through the floor, 0.4 mm oversize so the floor can move with the seasons
CBORE_D = 5.6               # counterbore from below for an M2 screw + M2 washer (OD 5.0)
CBORE_WOOD = 3.5            # wood left under the standoff, clamped by the screw
PLATE_HOLE_D = 2.2          # M2 clearance in the plate
PLATE_CNC_TOOL_D = 3.175      # end mill the CNC plate (plate_cnc) is made for: 1/8". Its dogbones are circles of this size
PLATE_CSK_D = 4.0           # 90 deg countersink in the plate (M2 countersunk head dk 3.8): TH3/TH5 have only
                            # 1.67 mm free radius to the MX top housings, so a button head would touch them

# ---- controller / OLED hood (a separate lid over the controller) ------------------------------------------------------
HOOD_X0 = 120.0             # key-side face of the hood: 0.97 mm past the last keycap (x 119.03)
HOOD_Y0 = 67.0              # front face of the hood (encoder side)
HOOD_FRONT_WALL = 3.0       # hood wall over the plate on the encoder side
HOOD_POCKET_Y0 = HOOD_Y0 + HOOD_FRONT_WALL                # 70.0: reset switch RSW1 (y 71..77.5) is inside
HOOD_BOT = PLATE_TOP                                      # the hood sits on the plate and on the lowered case wall
STACK_TOP = PCB_TOP + 13.0  # controller + OLED stack top (V20/V21 print-tested hood clearance; measure yours)
HOOD_CLEAR = 0.5
HOOD_ROOF = 3.0
HOOD_POCKET_TOP = STACK_TOP + HOOD_CLEAR                  # 26.45
HOOD_TOP = HOOD_POCKET_TOP + HOOD_ROOF                    # 29.45
OLED_WIN = (126.8, 135.0, 81.0, 106.8)                    # V21 window, OLED active area
WIN_R = 1.6
WIN_REBATE = 1.5            # rebate around the window on the underside for a 1 mm clear acrylic or glass pane
WIN_REBATE_D = 1.0
MAGNET_D, MAGNET_H = 4.2, 2.2      # pockets for 4 x 2 mm neodymium disc magnets (one in the case, one in the hood)
# magnet centres are computed in build_olive.py on the middle line of the wall (two on the outer wall, one on the back wall)

# ---- USB-C + power switch notch in the back wall -----------------------------------------------------------------------
# x covers the V21 print-tested left slot (124.19..137.60) and the V21 right slot mirrored into this frame (123.63..133.63),
# so both halves use the same notch and stay exact mirrors.
USB_X = (123.6, 137.6)
USB_Z0 = PCB_BOT + 0.08
USB_Z1 = PCB_TOP + 10.62    # same height above the PCB as V21's tested window
USB_R = 1.0
