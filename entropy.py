
import math
from collections import Counter


# Step 1: Calculate Shannon Entropy
def calculate_entropy(text):

    if not text:
        return 0.0

    frequency = Counter(text)
    total = len(text)

    entropy = 0.0

    for count in frequency.values():
        probability = count / total
        entropy -= probability * math.log2(probability)

    return entropy


# Step 2: Calculate Normalized Entropy
def calculate_normalized_entropy(text):

    if not text:
        return 0.0

    unique_characters = len(set(text))

    if unique_characters <= 1:
        return 0.0

    entropy = calculate_entropy(text)
    maximum_entropy = math.log2(unique_characters)

    return entropy / maximum_entropy


# Step 3: Classify Entropy
def classify_entropy(text):

    normalized_entropy = calculate_normalized_entropy(text)

    if normalized_entropy < 0.40:
        return "Low Entropy"

    elif normalized_entropy < 0.75:
        return "Medium Entropy"

    else:
        return "High Entropy"


# Step 4: Entropy-Based Compression Screening
def entropy_screening(text, code_lengths):

    if not text:
        return {
            "decision": "RAW STORAGE",
            "original_bits": 0,
            "estimated_payload_bits": 0,
            "estimated_header_bits": 0,
            "estimated_total_bits": 0
        }

    frequency = Counter(text)

    # Assume 8 bits per input character
    original_bits = len(text) * 8

    # Calculate estimated Huffman payload
    payload_bits = sum(
        frequency[char] * code_lengths[char]
        for char in frequency
    )

    # Simplified header estimate:
    # 8 bits for symbol + 8 bits for code length
    header_bits = len(frequency) * 16

    total_compressed_bits = payload_bits + header_bits

    if total_compressed_bits < original_bits:
        decision = "HUFFMAN COMPRESSION"
    else:
        decision = "RAW STORAGE"

    return {
        "decision": decision,
        "original_bits": original_bits,
        "estimated_payload_bits": payload_bits,
        "estimated_header_bits": header_bits,
        "estimated_total_bits": total_compressed_bits
    }
