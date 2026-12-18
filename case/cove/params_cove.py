"""Sofle Cove: the olive case's insides (cavity, battery, standoffs, magnets, USB notch, plate) with a new outside,
and the controller and OLED soldered low so the hood drops about 4 mm. Everything not set here is in ../olive/params_olive.py."""
from params_olive import *          # noqa

# ---- low controller + OLED stack (mm above the PCB top) ----------------------------------------------------------------
# The kit's controller sockets put the board top at +7.1 and the OLED at +8.4..+12.5 (upstream side photo, +-1 mm).
# Here the nice!nano is soldered straight into the PCB, held off it on a 1.5 mm shim, and the OLED rests on the
# controller's chips through a layer of tape, its pins soldered at that height. Nothing extra to buy.
CTRL_GAP = 1.5              # shim under the controller while soldering (room for the mid-mount USB-C's lower half)
CTRL_T = 1.6                # controller board
CTRL_PARTS = 1.3            # tallest parts on its top side (upstream: OLED underside sat 1.3 above the board top)
OLED_TAPE = 0.2             # one layer of electrical or Kapton tape between the chips and the OLED
OLED_H = 4.1                # OLED module, underside parts to glass top (upstream: +8.4..+12.5)
STACK_MARGIN = 0.5          # same margin the olive hood had over the measured 12.5
STACK_TOP = PCB_TOP + CTRL_GAP + CTRL_T + CTRL_PARTS + OLED_TAPE + OLED_H + STACK_MARGIN   # 22.15 (+9.2)
HOOD_CLEAR = 0.5
HOOD_ROOF = 2.5             # olive over the OLED; the window rebate leaves 1.5 mm round the window
HOOD_POCKET_TOP = STACK_TOP + HOOD_CLEAR                  # 22.65
HOOD_TOP = HOOD_POCKET_TOP + HOOD_ROOF                    # 25.15 (olive hood: 29.45)
USB_TOP = PCB_TOP + CTRL_GAP + CTRL_T + 3.3               # USB-C receptacle top (upstream: 3.3 above the board top)
USB_Z1 = PCB_TOP + 8.6      # notch top in the hood's back wall: room for a plug moulding up to 7.6 mm tall

# ---- hood footprint -----------------------------------------------------------------------------------------------------
HOOD_Y0 = 65.2              # front face (encoder side): a 4.8 mm front wall that carries the sloped front
HOOD_POCKET_Y0 = 70.0       # unchanged: the reset switch (y 71..77.5) stays inside the pocket

# ---- Cove shape ------------------------------------------------------------------------------------------------------------
SCOOP_DEPTH = 12.0          # deepest point of the thumb scoop, below the rim (x 26..152, deepest under the thumbs)
SCOOP_X = (26.0, 152.0)
SCOOP_LAND = 3.3            # flat rim kept between the cavity and the start of the scoop
TOP_ROUND = 1.5             # top outer edge, case and hood
BOTTOM_ROUND = 5.0          # bottom outer edge of the case (a 5 mm round-over)
HOOD_FLARE_END = WALL_TOP + 0.9   # the hood's outer side sweeps down to just above the rim
HOOD_LIP = 0.8              # vertical lip at the foot of the hood's sloped front
HOOD_RAMP = 2.4             # length of the sloped front
HOOD_KEY_CHAMFER = 0.6      # 45 degree chamfer on the key side, kept small: the pocket is open under that edge
HOOD_ROUND = 1.2            # round on the hood's outer edge (back and outer side)

OVERRIDES = ['STACK_TOP', 'HOOD_CLEAR', 'HOOD_ROOF', 'HOOD_POCKET_TOP', 'HOOD_TOP', 'USB_Z1', 'HOOD_Y0', 'HOOD_POCKET_Y0']
