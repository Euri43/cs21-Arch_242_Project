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