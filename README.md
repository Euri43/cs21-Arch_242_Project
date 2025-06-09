# Arch-242 Project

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

## How to Run Part A1 (Assembler)

To run the Arch-242 assembler:

```bash 
python3 parta1/assembler.py parta3/input.asm bin
```

This assembles input.asm and outputs a binary file.

To generate a hexadecimal output instead:
```python3 parta1/assembler.py parta3/input.asm hex```

The output will be written to output.bin or output.hex respectively.

## How to Run Part A2 (Emulator)
To run the Pyxel-based Arch-242 emulator:

```bash
python3 parta2/pyxel_emulator.py parta3/input.asm
```

This will open a Pyxel window simulating a 20×10 LED display.


The emulator internally assembles the file before execution.

Keyboard inputs are used to interact with the Snake game.
