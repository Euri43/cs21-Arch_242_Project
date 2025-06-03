import pyxel
import sys


def main():
    cli_args = sys.argv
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
    ACC: int = 0 # 4-bit accumulator
    CF: int = 0 # 1-bit carry flag

    TIMER = 0 # 8-bit timer

    IOA, IOB, IOC = 0, 0, 0 # 4-bit wide i/o

    # parse reg data with -192 to access these:
    grid_cells = [0] * 64 # 1 means it is on

    PC = 0 # for accessing instructions


    # for reference only!!
    bin_dict = {
        "rot-r": '00000000',
        "rot-l": '00000001',
        "rot-rc": '00000010',
        "rot-lc": '00000011',
        "from-mba": '00000100',
        "to-mba": '00000101',
        "from-mdc": '00000110',
        "to-mdc": "00000111",
        "addc-mba": "00001000",
        "add-mba": "00001001",
        "subc-mba": "00001010",
        "sub-mba": "00001011",
        "inc*-mba": "00001100",
        "dec*-mba": "00001101",
        "inc*-mdc": "00001110",
        "dec*-mdc": "00001111",
        "inc*-reg": "0001RRR0",
        "dec*-reg": "0001RRR1",
        "and-ba": "00011010",
        "xor-ba": "00011011",
        "or-ba": "00011100",
        "and*-mba": "00011101",
        "xor*-mba": "00011110",
        "or*-mba": "00011111",
        "to-reg": "0010RRR0",
        "from-reg": "0010RRR1",
        "clr-cf": "00101010",
        "set-cf": "00101011",
        "set-ei": "00101100",
        "clr-ei": "00101101",
        "ret": "00101110",
        "retc": "00101111",
        "from-pa": "00110000",
        "inc": "00110001",
        "to-ioa": "00110010",
        "to-iob": "00110011",
        "to-ioc": "00110100",
        "bcd": "00110110",
        "shutdown": "0011011100111110",
        "timer-start": "00111000",
        "timer-end": "00111001",
        "from-timerl": "00111010",
        "from-timerh": "00111011",
        "to-timerl": "00111100",
        "to-timerh": "00111101",
        "nop": "00111110",
        "dec": "00111111",
        "add": "010000000000iiii",
        "sub": "010000010000iiii",
        "and": "010000100000iiii",
        "xor": "010000110000iiii",
        "or": "010001000000iiii",
        "r4": "010001100000iiii",
        "timer": "010001110000iiii",
        "rarb": "0101XXXX0000YYYY",
        "rcrd": "0101XXXX0000YYYY",
        "acc": "0111iiii",
        "b-bit": "100KKBBBAAAAAAAA",
        "bnz-a": "10100BBBAAAAAAAA",
        "bnz-b": "10101BBBAAAAAAAA",
        "beqz": "10110BBBAAAAAAAA",
        "bnez": "10111BBBAAAAAAAA",
        "beqz-cf": "11000BBBAAAAAAAA",
        "bnez-cf": "11001BBBAAAAAAAA",
        "b-timer": "11010BBBAAAAAAAA",
        "bnz-d": "11011BBBAAAAAAAA",
        "b": "1110BBBBAAAAAAAA",
        "call": "1111BBBBAAAAAAAA",
    }

    def dec_to_bin(dec:int) -> str:
        bin_str = ""
        while dec > 0:
            if dec % 2 == 1:
                bin_str = "1" + bin_str
            else:
                bin_str = "0" + bin_str
            dec //= 2
        return bin_str

    def bin_to_dec(bin_str:str) -> int:
        power = len(bin_str) - 1
        ret = 0
        for i in bin_str:
            ret += int(i) * pow(2, power)
            power -= 1
        return ret


    # function for handling rotations
    def handle_rotations(current_line: str):
        nonlocal ACC, CF
        direction = current_line.split("-")[1]
        bin_acc = dec_to_bin(ACC).zfill(4)
        if direction == "r":
            bin_acc = bin_acc[-1] + bin_acc[:-1]
        elif direction == "l":
            bin_acc = bin_acc[1:] + bin_acc[0]
        elif direction == "rc":
            str_cf = str(CF)
            CF = int(bin_acc[-1])
            bin_acc = str_cf + bin_acc[:-1]
        elif direction == "lc":
            str_cf = str(CF)
            CF = int(bin_acc[0])
            bin_acc = bin_acc[1:] + str_cf
        else:
            print("no such rotation instruction")
        ACC = bin_to_dec(bin_acc)


    # reading the input.asm file
    f = [line for line in open(f'./{cli_args[1]}').read().split("\n") if line.replace(' ', '') != '']
    while PC < len(f):
        current_line = f[PC]
        if current_line.split("-")[0] == "rot":
            handle_rotations(current_line)   
        # handle instruction here
        PC += 1
        
    def update():
        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()

    def draw():
        pass
        
    pyxel.run(update, draw)

main()