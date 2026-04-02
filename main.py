"""CLI interface: reads a 21×21 QR matrix from stdin, prints the decoded message.

Input format: 21 lines, each containing 21 space-separated 0/1 values.
"""
import ast
from qr_decoder import QRDecoder


def main() -> None:
    lines = []
    while True:
        line = input()
        lines.append(line)
        stripped = "".join(lines).strip()
        if stripped.endswith("]]") or stripped.endswith("],]"):
            break
 
    qr = ast.literal_eval(stripped)
    decoder = QRDecoder()
    print(decoder.scan(qr))


if __name__ == "__main__":
    main()
