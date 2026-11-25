
# Canonical Huffman Coding


# Step 1: Calculate code lengths from Huffman Tree
def get_code_lengths(root):

    lengths = {}

    def traverse(node, depth):

        if node is None:
            return

        if node.char is not None:

            lengths[node.char] = max(1, depth)
            return

        traverse(node.left, depth + 1)
        traverse(node.right, depth + 1)

    traverse(root, 0)

    return lengths


# Step 2: Generate Canonical Huffman Codes
def generate_canonical_codes(lengths):

    if not lengths:
        return {}

    # Sort by code length and then character
    sorted_symbols = sorted(
        lengths.items(),
        key=lambda item: (item[1], item[0])
    )

    canonical_codes = {}

    code = 0
    previous_length = sorted_symbols[0][1]

    for char, length in sorted_symbols:

        # Shift code according to the new length
        code = code << (length - previous_length)

        # Convert integer to binary string
        canonical_codes[char] = format(
            code, "0" + str(length) + "b"
        )

        code += 1
        previous_length = length

    return canonical_codes


# Step 3: Encode using Canonical Codes
def canonical_encode(text, codes):

    encoded_data = ""

    for char in text:
        encoded_data += codes[char]

    return encoded_data


# Step 4: Decode using Canonical Codes
def canonical_decode(encoded_data, codes):

    reverse_codes = {
        code: char for char, code in codes.items()
    }

    prefixes = set()

    for code in reverse_codes:
        for i in range(1, len(code) + 1):
            prefixes.add(code[:i])

    decoded_text = ""
    current_code = ""

    for bit in encoded_data:

        if bit not in "01":
            raise ValueError("Invalid binary data")

        current_code += bit

        if current_code in reverse_codes:

            decoded_text += reverse_codes[current_code]
            current_code = ""

        elif current_code not in prefixes:

            raise ValueError("Invalid canonical code")

    if current_code:
        raise ValueError("Incomplete encoded sequence")

    return decoded_text
