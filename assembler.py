import re
import sys
from pathlib import Path


# Predefined Hack symbols
SYMBOLS = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    "SCREEN": 16384,
    "KBD": 24576
}

# R0 to R15
for i in range(16):
    SYMBOLS[f"R{i}"] = i


# Destination codes
DEST = {
    "": "000",
    "M": "001",
    "D": "010",
    "MD": "011",
    "A": "100",
    "AM": "101",
    "AD": "110",
    "AMD": "111"
}


# Jump codes
JUMP = {
    "": "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111"
}


# Computation codes
COMP = {
    "0":   "0101010",
    "1":   "0111111",
    "-1":  "0111010",
    "D":   "0001100",
    "A":   "0110000",
    "!D":  "0001101",
    "!A":  "0110001",
    "-D":  "0001111",
    "-A":  "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    "M":   "1110000",
    "!M":  "1110001",
    "-M":  "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101"
}


class AssemblerError(Exception):
    pass


def clean_line(line):
    # Remove comments and extra spaces
    line = line.split("//")[0]
    return line.strip()


def is_valid_symbol(symbol):
    return re.fullmatch(
        r"[A-Za-z_.$:][A-Za-z0-9_.$:]*",
        symbol
    ) is not None


def first_pass(source_lines):
    # Create symbol table
    symbol_table = SYMBOLS.copy()

    # Keep track of labels already declared
    defined_labels = {}

    # Store actual instructions
    instructions = []

    rom_address = 0

    for line_number, original_line in enumerate(
        source_lines, start=1
    ):

        line = clean_line(original_line)

        # Ignore blank lines
        if not line:
            continue

        # Handle labels
        if line.startswith("(") or line.endswith(")"):

            match = re.fullmatch(
                r"\(([A-Za-z_.$:][A-Za-z0-9_.$:]*)\)",
                line
            )

            if not match:
                raise AssemblerError(
                    f"Line {line_number}: Invalid label declaration"
                )

            label = match.group(1)

            # Duplicate label warning
            if label in defined_labels:

                first_line = defined_labels[label]

                print(
                    f"Warning: Line {line_number}: "
                    f"Label '{label}' is declared twice. "
                    f"First declared on line {first_line}. "
                    f"Keeping the first address."
                )

                continue

            if label in SYMBOLS:

                print(
                    f"Warning: Line {line_number}: "
                    f"'{label}' is a predefined symbol. "
                    f"Keeping its predefined address."
                )

                defined_labels[label] = line_number
                continue

            symbol_table[label] = rom_address
            defined_labels[label] = line_number

        else:

            instructions.append((line, line_number))
            rom_address += 1

    return symbol_table, instructions


def assemble_a_instruction(instruction, symbol_table, next_variable):

    symbol = instruction[1:].strip()

    if not symbol:
        raise AssemblerError("Empty A-instruction")

    # Numeric address
    if symbol.isdigit():

        address = int(symbol)

        if address > 32767:
            raise AssemblerError(
                "Address cannot exceed 32767"
            )

    else:

        if not is_valid_symbol(symbol):
            raise AssemblerError(
                f"Invalid symbol '{symbol}'"
            )

        # Allocate RAM address for a new variable
        if symbol not in symbol_table:

            if next_variable[0] > 16383:
                raise AssemblerError(
                    "No available RAM address for variable"
                )

            symbol_table[symbol] = next_variable[0]
            next_variable[0] += 1

        address = symbol_table[symbol]

    return format(address, "016b")


def assemble_c_instruction(instruction):

    dest = ""
    jump = ""

    # Separate jump part
    if ";" in instruction:

        if instruction.count(";") != 1:
            raise AssemblerError("Invalid jump instruction")

        instruction, jump = instruction.split(";")

    # Separate destination part
    if "=" in instruction:

        if instruction.count("=") != 1:
            raise AssemblerError("Invalid destination")

        dest, instruction = instruction.split("=")

    comp = instruction.strip()
    dest = dest.strip()
    jump = jump.strip()

    if comp not in COMP:
        raise AssemblerError(
            f"Invalid computation '{comp}'"
        )

    if dest not in DEST:
        raise AssemblerError(
            f"Invalid destination '{dest}'"
        )

    if jump not in JUMP:
        raise AssemblerError(
            f"Invalid jump '{jump}'"
        )

    return "111" + COMP[comp] + DEST[dest] + JUMP[jump]


def assemble(input_file, output_file):

    with open(input_file, "r") as file:
        source_lines = file.readlines()

    # PASS 1
    symbol_table, instructions = first_pass(source_lines)

    # PASS 2
    machine_code = []

    next_variable = [16]

    for instruction, line_number in instructions:

        try:

            if instruction.startswith("@"):

                binary = assemble_a_instruction(
                    instruction,
                    symbol_table,
                    next_variable
                )

            else:

                binary = assemble_c_instruction(
                    instruction
                )

            machine_code.append(binary)

        except AssemblerError as error:

            raise AssemblerError(
                f"Line {line_number}: {error}"
            )

    # Save machine code
    with open(output_file, "w") as file:

        for binary in machine_code:
            file.write(binary + "\n")

    print("Assembly completed successfully!")
    print(f"Input file: {input_file}")
    print(f"Output file: {output_file}")
    print(f"Instructions generated: {len(machine_code)}")


def main():

    if len(sys.argv) < 2 or len(sys.argv) > 3:

        print(
            "Usage: python3 assembler.py input.asm [output.hack]"
        )
        return

    input_file = Path(sys.argv[1])

    if not input_file.exists():

        print("Error: Input file not found.")
        return

    if len(sys.argv) == 3:

        output_file = Path(sys.argv[2])

    else:

        output_file = input_file.with_suffix(".hack")

    try:

        assemble(input_file, output_file)

    except AssemblerError as error:

        print("Assembly failed:", error)

    except OSError as error:

        print("File error:", error)


if __name__ == "__main__":
    main()
