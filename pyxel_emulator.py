import pyxel
import sys

# Constants
MEMORY_SIZE = 256
DISPLAY_WIDTH = 10
DISPLAY_HEIGHT = 20
MMIO_START = 192
MMIO_END = 241
LED_PIXEL_SIZE = 8  

def main():
    cli_args = sys.argv
    if len(cli_args) < 2:
        print("Usage: python pyxel_emulator.py <assembly_file.asm>")
        return
    
    pyxel.init(DISPLAY_WIDTH * LED_PIXEL_SIZE, DISPLAY_HEIGHT * LED_PIXEL_SIZE)
    

    # used to map the register name to the array index
    RA = 0
    RB = 1
    RC = 2
    RD = 3
    RE = 4
    RF = 5
    reg_dict = {
        "ra": 0,
        "rb": 1,
        "rc": 2,
        "rd": 3,
        "re": 4,
        "rf": 5
    }
    registers = [0] * 6
    ACC: int = 0 # 4-bit accumulator
    CF: int = 0 # 1-bit carry flag

    TIMER: int = 0 # 8-bit timer

    IOA, IOB, IOC = 0, 0, 0 # 4-bit wide i/o

    memory = [0] * 256

    PC = 0 # for accessing instructions


    # for reference only!!
    bin_dict = {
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
    def handle_from(current_line: str):
        nonlocal ACC, TIMER
        action = current_line.split("-")[1]
        if action == "mba":
            ACC = memory[bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))]
        elif action == "timerl":
            ACC = bin_to_dec(dec_to_bin(TIMER).zfill(8)[4:])
        elif action == "timerh":
            ACC = bin_to_dec(dec_to_bin(TIMER).zfill(8)[:4])
        elif action == "mdc":
            ACC = memory[bin_to_dec(dec_to_bin(registers[RD]).zfill(4) + dec_to_bin(registers[RC]).zfill(4))]
        elif action in ['ra', 'rb', 'rc', 'rd', 're', 'rf']:
            ACC = registers[reg_dict[action]]
        elif action == "pa":
            pass
        else:
            print("no such from instruction")
    def handle_to(current_line: str):
        nonlocal ACC, IOA, IOB, IOC, TIMER
        action = current_line.split("-")[1]
        if action == "mba":
            memory[bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))] = ACC
        elif action == "timerl":
            TIMER = bin_to_dec(dec_to_bin(TIMER).zfill(8)[:4] + dec_to_bin(ACC).zfill(4))
        elif action == "timerh":
            TIMER = bin_to_dec(dec_to_bin(ACC).zfill(4) + dec_to_bin(TIMER).zfill(8)[4:])
        elif action == "mdc":
            memory[bin_to_dec(dec_to_bin(registers[RD]).zfill(4) + dec_to_bin(registers[RC]).zfill(4))] = ACC
        elif action in ['ra', 'rb', 'rc', 'rd', 're', 'rf']:
            registers[reg_dict[action]] = ACC
        elif action == "ioa":
            IOA = ACC
        elif action == "iob":
            IOB = ACC
        elif action == "ioc":
            IOC = ACC
        else:
            print("no such to instruction")
        
    # reading the input.asm file
    f = [line for line in open(f'./{cli_args[1]}').read().split("\n") if line.replace(' ', '') != '']
    while PC < len(f):
        current_line = f[PC]
        identifier = current_line.split("-")[0]
        if identifier == "rot":
            handle_rotations(current_line)
        elif identifier == "from":
            handle_from(current_line)
        elif identifier == "to":
            handle_to(current_line)
        elif current_line == "to-mba":
            memory[bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))] = ACC
        elif current_line == "to-mdc":
            memory[bin_to_dec(dec_to_bin(registers[RD]) + dec_to_bin(registers[RC]))] = ACC
        elif current_line == "addc-mba":
            value = memory[bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))]
            result = ACC + value + CF
            CF = 1 if result > 0xF else 0
            ACC = result & 0xF
        elif current_line == "add-mba":
            ACC = (ACC + memory[bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))]) & 0xF
        elif current_line == "subc-mba":
            value = memory[bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))]
            result = ACC - value - CF
            CF = 1 if result < 0 else 0
            ACC = result & 0xF
        elif current_line == "sub-mba":
            ACC = (ACC - memory[bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))]) & 0xF
        elif current_line == "inc*-mba":
            addr = bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))
            memory[addr] = (memory[addr] + 1) & 0xF
        elif current_line == "dec*-mba":
            addr = bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))
            memory[addr] = (memory[addr] - 1) & 0xF
        elif current_line == "inc*-mdc":
            addr = bin_to_dec(dec_to_bin(registers[RD]) + dec_to_bin(registers[RC]))
            memory[addr] = (memory[addr] + 1) & 0xF
        elif current_line == "dec*-mdc":
            addr = bin_to_dec(dec_to_bin(registers[RD]) + dec_to_bin(registers[RC]))
            memory[addr] = (memory[addr] - 1) & 0xF
        elif current_line == "inc*-reg":
            registers[RA] = (registers[RA] + 1) & 0xF
        elif current_line == "dec*-reg":
            registers[RA] = (registers[RA] - 1) & 0xF
        elif current_line == "and-ba":
            ACC = ACC & registers[RB]
        elif current_line == "xor-ba":
            ACC = ACC ^ registers[RB]
        elif current_line == "or-ba":
            ACC = ACC | registers[RB]
        elif current_line == "and*-mba":
            addr = bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))
            memory[addr] &= ACC
        elif current_line == "xor*-mba":
            addr = bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))
            memory[addr] ^= ACC
        elif current_line == "or*-mba":
            addr = bin_to_dec(dec_to_bin(registers[RB]) + dec_to_bin(registers[RA]))
            memory[addr] |= ACC
        elif current_line == "to-reg":
            registers[RA] = ACC
        elif current_line == "clr-cf":
            CF = 0
        elif current_line == "set-cf":
            CF = 1
        elif current_line == "set-ei":
            EI = 1
        elif current_line == "clr-ei":
            EI = 0
        elif current_line == "ret":
            PC = TEMP
            continue
        elif current_line == "retc":
            PC = TEMP
            CF = 1
            continue
        elif current_line == "inc":
            ACC = (ACC + 1) & 0xF
        elif current_line == "to-ioa":
            memory[IOA] = ACC
        elif current_line == "to-iob":
            memory[IOB] = ACC
        elif current_line == "to-ioc":
            memory[IOC] = ACC
        elif current_line == "bcd":
            ACC = ((ACC // 10) << 4) | (ACC % 10)
        elif current_line == "shutdown":
            pyxel.quit()
        elif current_line == "timer-start":
            TIMER_RUNNING = True
        elif current_line == "timer-end":
            TIMER_RUNNING = False
        elif current_line == "to-timerl":
            TIMERL = ACC
        elif current_line == "to-timerh":
            TIMERH = ACC
        elif current_line == "nop":
            pass
        elif current_line == "dec":
            ACC = (ACC - 1) & 0xF
        elif current_line.startswith("add "):
            imm = int(current_line.split()[1])
            ACC = (ACC + imm) & 0xF
        elif current_line.startswith("sub "):
            imm = int(current_line.split()[1])
            ACC = (ACC - imm) & 0xF
        elif current_line.startswith("and "):
            imm = int(current_line.split()[1])
            ACC = ACC & imm
        elif current_line.startswith("xor "):
            imm = int(current_line.split()[1])
            ACC = ACC ^ imm
        elif current_line.startswith("or "):
            imm = int(current_line.split()[1])
            ACC = ACC | imm
        elif current_line.startswith("r4 "):
            imm = int(current_line.split()[1])
            ACC = (ACC << imm) & 0xF
        elif current_line.startswith("timer "):
            TIMER = int(current_line.split()[1])
        elif current_line.startswith("rarb "):
            imm = int(current_line.split()[1])
            registers[RB] = ((registers[RB] >> imm) | (registers[RB] << (4 - imm))) & 0xF
        elif current_line.startswith("rcrd "):
            imm = int(current_line.split()[1])
            registers[RD] = ((registers[RD] >> imm) | (registers[RD] << (4 - imm))) & 0xF
        elif current_line.startswith("acc "):
            ACC = int(current_line.split()[1]) & 0xF
        elif current_line.startswith("b-bit "):
            _, k, imm = current_line.split()
            if (ACC >> int(k)) & 1:
                PC = int(imm)
                continue
        elif current_line.startswith("bnz-a"):
            target = int(current_line.split()[-1])
            if ACC != 0:
                PC = target
                continue
        elif current_line.startswith("bnz-b"):
            target = int(current_line.split()[-1])
            if registers[RB] != 0:
                PC = target
                continue
        elif current_line.startswith("beqz"):
            target = int(current_line.split()[-1])
            if ACC == 0:
                PC = target
                continue
        elif current_line.startswith("bnez"):
            target = int(current_line.split()[-1])
            if ACC != 0:
                PC = target
                continue
        elif current_line.startswith("beqz-cf"):
            target = int(current_line.split()[-1])
            if CF == 0:
                PC = target
                continue
        elif current_line.startswith("bnez-cf"):
            target = int(current_line.split()[-1])
            if CF != 0:
                PC = target
                continue
        elif current_line.startswith("b-timer"):
            target = int(current_line.split()[-1])
            if TIMER_RUNNING:
                PC = target
                continue
        elif current_line.startswith("bnz-d"):
            target = int(current_line.split()[-1])
            if registers[RD] != 0:
                PC = target
                continue
        elif current_line.startswith("b "):
            PC = int(current_line.split()[1])
            continue
        elif current_line.startswith("call "):
            TEMP = PC + 1
            PC = int(current_line.split()[1])
            continue
    PC += 1

def update():
    if pyxel.btnp(pyxel.KEY_Q):
        pyxel.quit()

    def draw():
        pass

        
    pyxel.run(update, draw)

if __name__ == "__main__":
    main()