"""
QR Code Version 1 Decoder
=========================
Decodes a 21×21 QR code (version 1) with mask 0, byte mode,
error correction level H. No error correction is applied —
assumes a perfectly scanned code.
"""

SIZE = 21
MASK_FUNC = lambda r, c: (r + c) % 2 == 0   # mask 0
MAX_BITS = 76   # 4 (mode) + 8 (length) + 8*8 (max 8 chars)


def is_reserved(r: int, c: int) -> bool:
    """Check if a module belongs to a function pattern (not data).
    Reserved areas in version 1:
      - Top-left finder + separator + format info: rows 0-8, cols 0-8
      - Top-right finder + separator + format info: rows 0-8, cols 13-20
      - Bottom-left finder + separator + format info: rows 13-20, cols 0-8
      - Timing patterns: entire row 6 and column 6
    """
    if r <= 8 and c <= 8:
        return True
    if r <= 8 and c >= SIZE - 8:
        return True
    if r >= SIZE - 8 and c <= 8:
        return True
    if r == 6 or c == 6:
        return True
    return False


def extract_data_bits(qr: list[list[int]]) -> list[int]:
    """Read data bits from the QR matrix following the zigzag pattern.
    Traversal rules:
      - 2-column strips from right to left
      - First strip goes upward, next downward, alternating
      - Within each row: right column first, then left column
      - Skip column 6 (vertical timing pattern)
      - Skip all reserved modules
      - Apply mask 0: flip bit if (row + col) is even
    """
    bits = []
    col = SIZE - 1
    going_up = True

    while col >= 0 and len(bits) < MAX_BITS:
        if col == 6:          # skip timing column
            col -= 1
            continue

        rows = range(SIZE - 1, -1, -1) if going_up else range(SIZE)

        for row in rows:
            for dc in (0, -1):                # right col, then left col
                c = col + dc
                if c < 0 or is_reserved(row, c):
                    continue

                pixel = qr[row][c]
                if MASK_FUNC(row, c):         # mask 0 → flip
                    pixel ^= 1
                bits.append(pixel)

                if len(bits) >= MAX_BITS:
                    return bits

        col -= 2
        going_up = not going_up

    return bits


def bits_to_int(bits: list[int]) -> int:
    """Convert a list of 0/1 bits to an integer."""
    return int("".join(map(str, bits)), 2)


class QRDecoder:
    """Pipeline wrapper: 21×21 integer grid in → message string out."""

    def scan(self, qr: list[list[int]]) -> str:
        """Decode a version 1 QR code and return the message string.
            Steps:
            1. Extract raw data bits via zigzag traversal + mask
            2. Parse mode (4 bits) — expected 0100 (byte mode)
            3. Parse message length (8 bits)
            4. Read length × 8 data bits → ASCII characters
        """
        bits = extract_data_bits(qr)

        # Mode indicator (4 bits) — 0100 = byte mode
        mode = bits_to_int(bits[0:4])
        assert mode == 0b0100, f"Expected byte mode (0100), got {mode:04b}"

        # Character count (8 bits)
        length = bits_to_int(bits[4:12])

        # Data bytes
        chars = []
        for i in range(length):
            start = 12 + i * 8
            byte_val = bits_to_int(bits[start:start + 8])
            chars.append(chr(byte_val))

        return "".join(chars)
