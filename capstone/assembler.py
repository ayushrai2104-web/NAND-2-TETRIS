"""Hack assembler: translates a Hack .asm file into a .hack file.

Usage::

    python3 assembler.py Prog.asm

Extra feature (K = 8, K mod 3 = 2): prints a warning when the same label
is defined more than once.
"""

import sys
from pathlib import Path

COMP: dict[str, str] = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101",
    "!A": "0110001", "-D": "0001111", "-A": "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101",
}

JUMP: dict[str, str] = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}

PREDEFINED: dict[str, int] = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576,
    **{f"R{i}": i for i in range(16)},
}


def clean(lines: list[str]) -> list[tuple[int, str]]:
    """Remove comments, whitespace and blank lines.

    Parameters
    ----------
    lines : list of str
        Raw lines of the .asm file.

    Returns
    -------
    list of tuple of (int, str)
        Source line number and cleaned text of each remaining line.
    """
    result = []
    for number, line in enumerate(lines, start=1):
        text = line.split("//")[0].replace(" ", "").replace("\t", "").strip()
        if text:
            result.append((number, text))
    return result


def first_pass(code: list[tuple[int, str]]) -> dict[str, int]:
    """Record the ROM address of every label and warn about duplicates.

    Parameters
    ----------
    code : list of tuple of (int, str)
        Cleaned lines from :func:`clean`.

    Returns
    -------
    dict of str to int
        Symbol table with predefined symbols and labels.
    """
    symbols = dict(PREDEFINED)
    first_seen: dict[str, int] = {}
    address = 0
    for number, text in code:
        if text.startswith("(") and text.endswith(")"):
            label = text[1:-1]
            if label in first_seen:
                print(f"Warning: line {number}: label '{label}' is already "
                      f"defined on line {first_seen[label]}; "
                      f"keeping the first one")
                continue
            first_seen[label] = number
            symbols[label] = address
        else:
            address += 1
    return symbols


def translate_c(text: str) -> str:
    """Translate a C-instruction (dest=comp;jump) into 16 bits.

    Parameters
    ----------
    text : str
        Cleaned C-instruction.

    Returns
    -------
    str
        16-character binary string.
    """
    dest, comp = text.split("=", 1) if "=" in text else ("", text)
    comp, jump = comp.split(";", 1) if ";" in comp else (comp, "")
    d_bits = "".join("1" if r in dest else "0" for r in "ADM")
    return "111" + COMP[comp] + d_bits + JUMP[jump]


def second_pass(code: list[tuple[int, str]],
                symbols: dict[str, int]) -> list[str]:
    """Translate every instruction into 16 bits, allocating variables.

    Parameters
    ----------
    code : list of tuple of (int, str)
        Cleaned lines from :func:`clean`.
    symbols : dict of str to int
        Symbol table from :func:`first_pass`; new variables are added.

    Returns
    -------
    list of str
        Binary machine code, one instruction per entry.
    """
    output = []
    next_var = 16
    for _, text in code:
        if text.startswith("("):
            continue
        if text.startswith("@"):
            value = text[1:]
            if value.isdigit():
                address = int(value)
            else:
                if value not in symbols:
                    symbols[value] = next_var
                    next_var += 1
                address = symbols[value]
            output.append(format(address, "016b"))
        else:
            output.append(translate_c(text))
    return output


def main() -> None:
    """Assemble the file given on the command line into a .hack file."""
    source = Path(sys.argv[1])
    code = clean(source.read_text().splitlines())
    symbols = first_pass(code)
    binary = second_pass(code, symbols)
    target = source.with_suffix(".hack")
    target.write_text("\n".join(binary) + "\n")
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
