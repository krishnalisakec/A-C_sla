
class TableDrivenDecoder:

    def __init__(self, canonical_codes):
        self.lookup_table = {}

        # Build decoding lookup table
        for character, code in canonical_codes.items():
            self.lookup_table[code] = character

        self.max_code_length = max(
            (len(code) for code in canonical_codes.values()),
            default=0
        )

    def decode(self, encoded_data):

        if not encoded_data:
            return ""

        decoded_text = ""
        current_code = ""

        for bit in encoded_data:

            if bit not in ("0", "1"):
                raise ValueError("Invalid binary data")

            current_code += bit

            if current_code in self.lookup_table:
                decoded_text += self.lookup_table[current_code]
                current_code = ""

            elif len(current_code) >= self.max_code_length:
                raise ValueError("Invalid Huffman code")

        if current_code:
            raise ValueError("Incomplete Huffman code")

        return decoded_text
