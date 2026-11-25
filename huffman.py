
import heapq
from collections import Counter


# Node class for Huffman Tree
class Node:

    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None


# Step 1: Build Huffman Tree
def build_huffman_tree(text):

    if not text:
        return None

    # Calculate character frequencies
    frequency = Counter(text)

    print("\nCharacter Frequencies:")

    for char, freq in frequency.items():
        print(repr(char), ":", freq)

    # Create Min-Heap
    heap = []
    counter = 0

    for char, freq in frequency.items():

        node = Node(char, freq)

        heapq.heappush(
            heap, (freq, counter, node)
        )

        counter += 1

    # Build Huffman Tree
    while len(heap) > 1:

        freq1, _, left = heapq.heappop(heap)
        freq2, _, right = heapq.heappop(heap)

        new_node = Node(None, freq1 + freq2)

        new_node.left = left
        new_node.right = right

        heapq.heappush(
            heap, (new_node.freq, counter, new_node)
        )

        counter += 1

    return heap[0][2]


# Step 2: Generate Huffman Codes
def generate_codes(root):

    codes = {}

    def traverse(node, code):

        if node is None:
            return

        # Leaf node
        if node.char is not None:

            codes[node.char] = code if code else "0"
            return

        traverse(node.left, code + "0")
        traverse(node.right, code + "1")

    traverse(root, "")

    return codes


# Step 3: Encode Original Text
def encode_text(text, codes):

    encoded_text = ""

    for char in text:
        encoded_text += codes[char]

    return encoded_text


# Step 4: Decode Encoded Binary Data
def decode_text(encoded_text, root):

    if root is None:
        if encoded_text:
            raise ValueError("Invalid encoded data")
        return ""

    # Handle input with only one unique character
    if root.char is not None:

        if any(bit != "0" for bit in encoded_text):
            raise ValueError("Invalid encoded data")

        return root.char * len(encoded_text)

    decoded_text = ""
    current = root

    for bit in encoded_text:

        if bit == "0":
            current = current.left

        elif bit == "1":
            current = current.right

        else:
            raise ValueError("Encoded data must contain only 0 and 1")

        if current is None:
            raise ValueError("Invalid encoded sequence")

        # Character found
        if current.char is not None:

            decoded_text += current.char
            current = root

    if current != root:
        raise ValueError("Incomplete encoded sequence")

    return decoded_text
