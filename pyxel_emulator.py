import pyxel
import sys


def main():
    cli_args = sys.argv
    pyxel.init(80, 160)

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
            pass
        elif current_line == "to-mdc":
            pass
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
            pass
        elif current_line == "dec*-mba":
            pass
        elif current_line == "inc*-mdc":
            pass
        elif current_line == "dec*-mdc":
            pass
        elif current_line == "inc*-reg":
            pass
        elif current_line == "dec*-reg":
            pass
        elif current_line == "and-ba":
            pass
        elif current_line == "xor-ba":
            pass
        elif current_line == "or-ba":
            pass
        elif current_line == "and*-mba":
            pass
        elif current_line == "xor*-mba":
            pass
        elif current_line == "or*-mba":
            pass
        elif current_line == "to-reg":
            pass
        elif current_line == "clr-cf":
            pass
        elif current_line == "set-cf":
            pass
        elif current_line == "set-ei":
            pass
        elif current_line == "clr-ei":
            pass
        elif current_line == "ret":
            pass
        elif current_line == "retc":
            pass
        elif current_line == "inc":
            pass
        elif current_line == "to-ioa":
            pass
        elif current_line == "to-iob":
            pass
        elif current_line == "to-ioc":
            pass
        elif current_line == "bcd":
            pass
        elif current_line == "shutdown":
            pyxel.quit()
        elif current_line == "timer-start":
            pass
        elif current_line == "timer-end":
            pass
        elif current_line == "to-timerl":
            pass
        elif current_line == "to-timerh":
            pass
        elif current_line == "nop":
            pass
        elif current_line == "dec":
            pass
        elif current_line == "add <imm>":
            pass
        elif current_line == "sub <imm>":
            pass
        elif current_line == "and <imm>":
            pass
        elif current_line == "xor <imm>":
            pass
        elif current_line == "or <imm>":
            pass
        elif current_line == "r4 <imm>":
            pass
        elif current_line == "timer <imm>":
            pass
        elif current_line == "rarb <imm>":
            pass
        elif current_line == "rcrd <imm>":
            pass
        elif current_line == "acc <imm>":
            pass
        elif current_line == "b-bit <k> <imm>":
            pass
        elif current_line == "bnz-a <imm>":
            target = int(current_line.split()[-1])
            if ACC != 0:
                PC = target
                continue
        elif current_line == "bnz-b <imm>":
            target = int(current_line.split()[-1])
            if registers[RB] != 0:
                PC = target
                continue
        elif current_line == "beqz <imm>":
            pass
        elif current_line == "bnez <imm>":
            pass
        elif current_line == "beqz-cf <imm>":
            pass
        elif current_line == "bnez-cf <imm>":
            pass
        elif current_line == "b-timer <imm>":
            pass
        elif current_line == "bnz-d <imm>":
            pass
        elif current_line == "b <imm>":
            pass
        elif current_line == "call <imm>":
            pass
        PC += 1
        
    def update():
        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()

    def draw():
        pass
        
    pyxel.run(update, draw)

main()