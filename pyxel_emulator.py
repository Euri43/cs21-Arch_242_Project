import pyxel
pyxel.init(80, 160)

# used to map the register name to the array index
reg_dict = {
    "RA": 0,
    "RB": 1,
    "RC": 2,
    "RD": 3,
    "RE": 4,
    "RF": 5,
    }
registers = [0] * 6
ACC = 0 # 4-bit accumulator
CF = 0 # 1-bit carry flag

TIMER = 0 # 8-bit timer

IOA, IOB, IOC = 0, 0, 0 # 4-bit wide i/o

def update():
    if pyxel.btnp(pyxel.KEY_Q):
        pyxel.quit()

def draw():
    pass
    
pyxel.run(update, draw)


# parse reg data with -192 to access these:
grid_cells = [0] * 64 # 1 means it is on
