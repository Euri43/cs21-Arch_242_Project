import sys

cli_args = sys.argv
if len(cli_args) != 3:
    raise ValueError("Incorrect number of CLI arguments!")

output_format = cli_args[2]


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
    "add": "010000000000iiii",
    "sub": "010000010000iiii",
    "and": "010000100000iiii",
    "xor": "010000110000iiii",
    "or": "010001000000iiii",
    # –: 01000101 0000iiii,
    "r4": "010001100000iiii",
    "timer": "010001110000iiii",
    # –: 1001000,
    # –: 1001001,
    # –: 1001010,
    # –: 1001011,
    # YYY: 1001100,
    # YYY: 1001101,
    # YYY: 1001110,
    # YYY: 1001111,
    "rarb": "0101XXXX0000YYYY",
    "rcrd": "0110XXXX0000YYYY",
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

dec_to_hex = {
    10: 'a',
    11: 'b',
    12: 'c',
    13: 'd',
    14: 'e',
    15: 'f',
}

register_dict = {
    'ra': '000',
    'rb': '001',
    'rc': '010',
    'rd': '011',
    're': '100',
    'rf': '101'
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

def dec_to_bin(dec:int) -> str:
    bin_str = ""
    while dec > 0:
        if dec % 2 == 1:
            bin_str = "1" + bin_str
        else:
            bin_str = "0" + bin_str
        dec //= 2
    return bin_str

def parse_inst_to_bin(inst:str) -> str:
    split_inst = inst.split(" ")
    inst = split_inst[0]
    imm = split_inst[1] if len(split_inst) > 1 else None
    imm_2 = split_inst[2] if len(split_inst) > 2 else None
    #imm_2 = split_inst[1] if len(split_inst) > 2 else None

    bin_str = bin_dict[inst]
    if imm:
        if "iiii" in bin_str:
            imm_bits = dec_to_bin(int(imm)).zfill(4)
            imm_bits = imm_bits[len(imm_bits) - 4:]
            bin_str = bin_str.replace("iiii", imm_bits)
        elif "XXXX" in bin_str and "YYYY" in bin_str:
            imm_bits = dec_to_bin(int(imm)).zfill(8)
            imm_bits = imm_bits[len(imm_bits) - 8:]
            bin_str = bin_str.replace("XXXX", imm_bits[:5])
            bin_str = bin_str.replace("YYYY", imm_bits[5:])
        
        elif "BBBBAAAAAAAA" in bin_str:
            imm_bits = dec_to_bin(int(imm)).zfill(12)
            imm_bits = imm_bits[len(imm_bits) - 12:]
            bin_str = bin_str.replace("BBBBAAAAAAAA", imm_bits)
        elif "BBBAAAAAAAA" in bin_str:
            imm_bits = dec_to_bin(int(imm)).zfill(11)
            imm_bits = imm_bits[len(imm_bits) - 11:]
            bin_str = bin_str.replace("BBBAAAAAAAA", imm_bits)
            if imm_2:
                k_bits = dec_to_bin(int(imm_2)).zfill(2)
                bin_str = bin_str.replace("KK", k_bits)
    if "RRR" in bin_str:
        if imm is None or imm.lower() not in register_dict:
            raise ValueError(f"Missing or invalid register name in: {inst} {imm}")
            bin_str = bin_str.replace("RRR", register_dict[imm.lower()])
            #bin_str = bin_str.replace("RRR", register_dict[inst.split("-")[1]])
    return bin_str.ljust(16, '0')

try:
    f = [line for line in open(f'./{cli_args[1]}').read().split("\n") if line.replace(' ', '') != '']

    with open("output.txt", "w") as o:
        for line in f:
            line = line.strip()

            # Handle .byte directive
            if line.lower().startswith(".byte"):
                parts = line.split()
                if len(parts) != 2:
                    raise ValueError(f"Invalid .byte directive: {line}")
                byte_val = parts[1]
                if not byte_val.lower().startswith("0x"):
                    raise ValueError(f".byte value must be in hex format (e.g., 0x1f): {line}")

                byte_val_int = int(byte_val, 16)
                if not (0 <= byte_val_int <= 0xff):
                    raise ValueError(f".byte value out of range (0x00–0xff): {line}")

                bin_str = dec_to_bin(byte_val_int).zfill(8).rjust(16, '0')

            else:
                bin_str = parse_inst_to_bin(line)

            if output_format == "bin":
                o.write(bin_str + "\n")
            elif output_format == "hex":
                o.write(bin_to_hex(bin_str) + "\n")
            else:
                raise ValueError("Invalid output format!")
        
        
except FileNotFoundError:
    print("There is no file with this pathname!")