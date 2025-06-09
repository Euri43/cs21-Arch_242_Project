import pyxel
import sys

# Constants
MEMORY_SIZE = 256
DISPLAY_WIDTH = 20
DISPLAY_HEIGHT = 10
MMIO_START = 192
MMIO_END = 241
LED_PIXEL_SIZE = 8  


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

def main():
    memory = [0] * 256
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
    reg_dict = {
        "ra": 0,
        "rb": 1,
        "rc": 2,
        "rd": 3,
        "re": 4,
    }
    registers = [0] * 5
    ACC: int = 0 # 4-bit accumulator
    CF: int = 0 # 1-bit carry flag
    IOA: int = 0 # 4-bit wide i/o
    TEMP: int = 0
    PC: int = 0 # for accessing instructions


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
        nonlocal ACC, memory
        action = current_line.split("-")[1]
        if action == "mba":
            ACC = bin_to_dec(dec_to_bin(memory[bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))]).zfill(4)[-4:])
        elif action == "mdc":
            ACC = bin_to_dec(dec_to_bin(memory[bin_to_dec(dec_to_bin(registers[RD]).zfill(4) + dec_to_bin(registers[RC]).zfill(4))]).zfill(4)[-4:])
        elif action.startswith("reg"):
            reg = current_line.split(" ")[1]
            ACC = registers[int(reg)]
        elif action == "ioa":
            ACC = IOA
        else:
            print("no such from instruction")

    def handle_to(current_line: str):
        nonlocal ACC, IOA, memory
        action = current_line.split("-")[1]
        if action == "mba":
            memory[bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))] = ACC
        elif action == "mdc":
            memory[bin_to_dec(dec_to_bin(registers[RD]).zfill(4) + dec_to_bin(registers[RC]).zfill(4))] = ACC
        elif action.startswith("reg"):
            reg = current_line.split(" ")[1]
            registers[int(reg)] = ACC
        else:
            print("no such to instruction")
    def draw():
        nonlocal RE, registers, memory
        pyxel.cls(0)  # Clear screen with black
        for col in range(DISPLAY_HEIGHT * LED_PIXEL_SIZE):
            pyxel.rect(
                (DISPLAY_HEIGHT * LED_PIXEL_SIZE) + 1,
                col,
                1,
                1,
                7
            )
        index = 0
        for i in range(MMIO_START, MMIO_END):
            col_data = memory[i] # shift 4 since that's the only part relevant ata
            bin_col_data = dec_to_bin(col_data).zfill(8)[4:]
            bin_col_data = bin_col_data[::-1]
            for bit in range(4):
                if bin_col_data[bit] == "1":
                    pyxel.rect(
                        (((index % 5)*5) + bit) * LED_PIXEL_SIZE,
                        (index // 5) * LED_PIXEL_SIZE,
                        LED_PIXEL_SIZE,
                        LED_PIXEL_SIZE,
                        7
                    )
            index += 1
        
        pyxel.text(
            15*LED_PIXEL_SIZE,
            5*LED_PIXEL_SIZE,
            str(memory[0]),
            7
        )
    f = [line for line in open(f'./{cli_args[1]}').read().split("\n") if line.replace(' ', '') != '']
    def update():
        nonlocal PC, ACC, CF, RA, RB, RC, RD, RE, TEMP, f, IOA, registers, memory
        if memory[255] == 1:
            memory = [0] * 256
            registers = [0] * 5
        # print("direction:", registers[RE])
        if PC >= (len(f)*2):
            pyxel.quit()
        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()
        if pyxel.btn(pyxel.KEY_UP):
            IOA = IOA | 0b0001
        else:
            IOA = IOA & 0b1110
        if pyxel.btn(pyxel.KEY_DOWN):
            IOA = IOA | 0b0010
        else:
            IOA = IOA & 0b1101
        if pyxel.btn(pyxel.KEY_LEFT):
            IOA = IOA | 0b0100
        else:
            IOA = IOA & 0b1011
        if pyxel.btn(pyxel.KEY_RIGHT):
            IOA = IOA | 0b1000
        else:
            IOA = IOA & 0b0111
        
        # reading the input.asm file
        current_line = f[PC // 2]
        identifier = current_line.split("-")[0]
        
        if identifier == "rot":
            handle_rotations(current_line)
        elif identifier == "from":
            handle_from(current_line)
        elif identifier == "to":
            handle_to(current_line)
        elif current_line == "addc-mba":
            mem_value = memory[bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))]
            result = ACC + mem_value + CF
            CF = 1 if result > 0xF else 0
            ACC = result & 0xF
        elif current_line == "add-mba":
            result = bin_to_dec(dec_to_bin(ACC + memory[bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))]))
            CF = 1 if result < 0 else 0
            ACC = result & 0xF
            
        elif current_line == "subc-mba":
            mem_value = memory[bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))]
            result = ACC - mem_value + CF
            CF = 1 if result < 0 else 0
            ACC = result & 0xF
        elif current_line == "sub-mba":
            ACC = (ACC - memory[bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))]) & 0xF

        elif current_line == "inc*-mba":
            addr = bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))
            memory[addr] = (memory[addr] + 1) & 0xF
        elif current_line == "dec*-mba":
            addr = bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))
            memory[addr] = (memory[addr] - 1) & 0xF
        elif current_line == "inc*-mdc":
            addr = bin_to_dec(dec_to_bin(registers[RD]).zfill(4) + dec_to_bin(registers[RC]).zfill(4))
            memory[addr] = (memory[addr] + 1) & 0xF
        elif current_line == "dec*-mdc":
            addr = bin_to_dec(dec_to_bin(registers[RD]).zfill(4) + dec_to_bin(registers[RC]).zfill(4))
            memory[addr] = (memory[addr] - 1) & 0xF
        elif current_line.startswith("inc*-reg"):
            reg = int(current_line.split(" ")[1])
            registers[reg] = (registers[reg] + 1) & 0xF
        elif current_line.startswith("dec*-reg"):
            reg = current_line.split(" ")[1]
            registers[int(reg)] = (registers[int(reg)] - 1) & 0xF
        elif current_line == "and-ba":
            mem_value = memory[bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))]
            ACC = mem_value & ACC
        elif current_line == "xor-ba":
            mem_value = memory[bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))]
            ACC = mem_value ^ ACC
        elif current_line == "or-ba":
            mem_value = memory[bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))]
            ACC = mem_value | ACC
            
        elif current_line == "and*-mba":
            addr = bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))
            memory[addr] &= ACC
        elif current_line == "xor*-mba":
            addr = bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))
            memory[addr] ^= ACC
        elif current_line == "or*-mba":
            addr = bin_to_dec(dec_to_bin(registers[RB]).zfill(4) + dec_to_bin(registers[RA]).zfill(4))
            memory[addr] |= ACC
            
        elif current_line == "clr-cf":
            CF = 0
        elif current_line == "set-cf":
            CF = 1
            
        elif current_line == "ret":
            bin_pc = dec_to_bin(PC).zfill(16)
            bin_temp = dec_to_bin(TEMP).zfill(16)
            PC = bin_to_dec(bin_pc[:4] + bin_temp[4:])
            TEMP = 0
            
        elif current_line == "inc":
            ACC = (ACC + 1) & 0xF

        elif current_line == "bcd":
            if ACC >= 0 or CF == 1:
                ACC = (ACC + 6) & 0xF
                CF = 1

        elif current_line == "shutdown":
            pyxel.quit()
            
        elif current_line == "nop":
            PC += 2
            return
        
        elif current_line == "dec":
            ACC = (ACC - 1) & 0xF
            
        elif current_line.startswith("add "):
            imm = int(current_line.split(" ")[1]) % 16
            ACC = (ACC + imm) & 0xF
            
        elif current_line.startswith("sub "):
            imm = int(current_line.split(" ")[1]) % 16
            ACC = (ACC - imm) & 0xF
            
        elif current_line.startswith("and "):
            imm = int(current_line.split(" ")[1]) % 16
            ACC = ACC & imm
            
        elif current_line.startswith("xor "):
            imm = int(current_line.split(" ")[1]) % 16
            ACC = ACC ^ imm
            
        elif current_line.startswith("or "):
            imm = int(current_line.split(" ")[1]) % 16
            ACC = ACC | imm
            
        elif current_line.startswith("r4 "):
            imm = int(current_line.split(" ")[1]) % 16
            RE = imm & 0xF
            
        elif current_line.startswith("rarb "):
            imm = dec_to_bin(int(current_line.split(" ")[1]) % 256).zfill(8)
            rb_val = imm[:4]
            ra_val = imm[4:]
            registers[RB] = bin_to_dec(rb_val)
            registers[RA] = bin_to_dec(ra_val)
        elif current_line.startswith("rcrd "):
            imm = dec_to_bin(int(current_line.split(" ")[1]) % 256).zfill(8)
            rd_val = imm[:4]
            rc_val = imm[4:]
            registers[RD] = bin_to_dec(rd_val)
            registers[RC] = bin_to_dec(rc_val)
            
        elif current_line.startswith("acc "):
            ACC = int(current_line.split(" ")[1]) & 0xF
            
        elif current_line.startswith("b-bit "):
            _, k, imm = current_line.split(" ")
            if (ACC >> int(k)) & 1:
                PC = bin_to_dec(dec_to_bin(PC).zfill(16)[:5] + dec_to_bin(int(imm)).zfill(11))
                return
            
        elif current_line.startswith("bnz-a"):
            target = int(current_line.split(" ")[1])
            if registers[RA] != 0:
                PC = bin_to_dec(dec_to_bin(PC).zfill(16)[:5] + dec_to_bin(int(target)).zfill(11))
                return
                
        elif current_line.startswith("bnz-b"):
            target = int(current_line.split(" ")[1])
            if registers[RB] != 0:
                PC = bin_to_dec(dec_to_bin(PC).zfill(16)[:5] + dec_to_bin(int(target)).zfill(11))
                return

        elif current_line.startswith("bnez "):
            target = int(current_line.split(" ")[1])
            if ACC != 0:
                PC = bin_to_dec(dec_to_bin(PC).zfill(16)[:5] + dec_to_bin(int(target)).zfill(11))
                return
        elif current_line.startswith("beqz "):
            target = int(current_line.split(" ")[1])
            if ACC == 0:
                PC = bin_to_dec(dec_to_bin(PC).zfill(16)[:5] + dec_to_bin(int(target)).zfill(11))
                return

                
        elif current_line.startswith("beqz-cf"):
            target = int(current_line.split(" ")[1])
            if CF == 0:
                PC = bin_to_dec(dec_to_bin(PC).zfill(16)[:5] + dec_to_bin(int(target)).zfill(11))
                return
        elif current_line.startswith("bnez-cf"):
            target = int(current_line.split(" ")[1])
            if CF != 0:
                PC = bin_to_dec(dec_to_bin(PC).zfill(16)[:5] + dec_to_bin(int(target)).zfill(11))
                return
                
        elif current_line.startswith("bnz-d"):
            target = int(current_line.split(" ")[1])
            if registers[RD] != 0:
                PC = bin_to_dec(dec_to_bin(PC).zfill(16)[:5] + dec_to_bin(int(target)).zfill(11))
                return
        elif current_line.startswith("b "):
            target = int(current_line.split(" ")[1])
            PC = bin_to_dec(dec_to_bin(PC).zfill(16)[:4] + dec_to_bin(int(target)).zfill(12))
            return
        elif current_line.startswith("call "):
            TEMP = PC + 2
            target = int(current_line.split(" ")[1])
            PC = bin_to_dec(dec_to_bin(PC).zfill(16)[:4] + dec_to_bin(int(target)).zfill(12))
            return
        PC += 2

    
    pyxel.run(update, draw)


        
if __name__ == "__main__":
    main()