import sys
cli_args = sys.argv
if len(cli_args) != 3:
    raise ValueError("Incorrect number of CLI arguments!")
output_format = cli_args[2]
f = [line for line in open(f'./{cli_args[1]}').read().split("\n") if line.replace(' ', '') != '']
# 4 bits each
map_reg_names = {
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
    # –: 110101,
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
    "add <imm>": "010000000000iiii",
    "sub <imm>": "010000010000iiii",
    "and <imm>": "010000100000iiii",
    "xor <imm>": "010000110000iiii",
    "or <imm>": "010001000000iiii",
    # –: 01000101 0000iiii,
    "r4 <imm>": "010001100000iiii",
    "timer <imm>": "010001110000iiii",
    # –: 1001000,
    # –: 1001001,
    # –: 1001010,
    # –: 1001011,
    # YYY: 1001100,
    # YYY: 1001101,
    # YYY: 1001110,
    # YYY: 1001111,
    "rarb <imm>": "0101XXXX0000YYYY",
    "rcrd <imm>": "0101XXXX0000YYYY",
    "acc <imm>": "0111iiii",
    "b-bit <k> <imm>": "100KKBBBAAAAAAAA",
    "bnz-a <imm>": "10100BBBAAAAAAAA",
    "bnz-b <imm>": "10101BBBAAAAAAAA",
    "beqz <imm>": "10110BBBAAAAAAAA",
    "bnez <imm>": "10111BBBAAAAAAAA",
    "beqz-cf <imm>": "11000BBBAAAAAAAA",
    "bnez-cf <imm>": "11001BBBAAAAAAAA",
    "b-timer <imm>": "11010BBBAAAAAAAA",
    "bnz-d <imm>": "11011BBBAAAAAAAA",
    "b <imm>": "1110BBBBAAAAAAAA",
    "call <imm>": "1111BBBBAAAAAAAA",
}

dec_to_hex = {
    10: 'a',
    11: 'b',
    12: 'c',
    13: 'd',
    14: 'e',
    15: 'f',
}

def bin_to_hex(bin_str: str) -> str:
    hex_str = ''
    # cut into groups of 4
    groups_of_4 = []
    counter = 0
    temp = ''
    for i in bin_str:
        temp += i
        counter += 1
        if counter == 4:
            counter = 0
            groups_of_4.append(temp)
            temp = ''
    # parse groups of 4 -> decimal -> hex
    for g in groups_of_4:
        base10 = 0
        power = 3
        for i in g:
            if i == "1":
                base10 += pow(2, power)
            power -= 1
            
        # append to hex_str
        if base10 < 10:
            hex_str += str(base10)
        else:
            hex_str += dec_to_hex[base10]
    return hex_str

for line in f:
    # hex version
    print(bin_to_hex(bin_dict[line].replace(" ", '')))
    # bin version
    print(bin_dict[line])