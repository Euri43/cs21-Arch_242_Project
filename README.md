## Group Members and Contributions

- **BARBON, Alfonzo Euri P.**
  - Part A1, Part A2

- **BUIZON, Jeremiah Ryan P.**
  - Part A1, Part A2, Part A3

- **MAYUYU, Jon Gabrel C.**
  - Part B (pc_logic, instmem, main_decoder, temp_register, shutdown)

- **PADILLA, Anika Mae E.**
  - Part B (ALUs, regfile, datamem)

---

## Project Structure
- `README.md`
- `parta1` folder
  - `assembler.py`  # Arch-242 assembler
- `parta2` folder
  - `pyxel_emulator.py`  # Pyxel-based Arch-242 emulator
- `parta3` folder
  - `input.asm`  # Snake game written in Arch-242 assembly
- `partb` folder
  - `Arch_242.circ`  # Logisim circuit file
    
---

## How to Run Part A1 Implementation

From the root directory of the repository, run the assembler from `parta1` using:

```bash
python3 parta1/assembler.py parta3/input.asm bin

# This compiles input.asm into a binary format (output.bin).

To output in hexadecimal format instead, use:


- **How to run Part A2 implementation:**