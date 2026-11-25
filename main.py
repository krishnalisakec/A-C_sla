
import os
import time
from collections import Counter

from huffman import (
    build_huffman_tree,
    generate_codes
)

from canonical import (
    get_code_lengths,
    generate_canonical_codes,
    canonical_encode
)

from entropy import (
    calculate_entropy,
    calculate_normalized_entropy,
    classify_entropy,
    entropy_screening
)

from decoder import TableDrivenDecoder


# Dataset folder
DATASET_FOLDER = "datasets"

DATASET_FILES = [
    "low_entropy.txt",
    "medium_entropy.txt",
    "high_entropy.txt",
    "sample_text.txt"
]


def process_dataset(filename):

    filepath = os.path.join(DATASET_FOLDER, filename)

    print("\n" + "=" * 65)
    print("DATASET:", filename)
    print("=" * 65)

    # Read actual text file
    with open(filepath, "r", encoding="utf-8") as file:
        text = file.read()

    if not text:
        print("Dataset is empty. Skipping.")
        return

    print("\nOriginal Text:")
    print(text)

    print("\nOriginal Characters:", len(text))

    # Shannon Entropy
    entropy = calculate_entropy(text)
    normalized_entropy = calculate_normalized_entropy(text)
    category = classify_entropy(text)

    print("\nSHANNON ENTROPY ANALYSIS")
    print("Shannon Entropy:", round(entropy, 4))
    print("Normalized Entropy:", round(normalized_entropy, 4))
    print("Entropy Category:", category)

    # Character Frequencies
    frequency = Counter(text)

    print("\nCHARACTER FREQUENCIES")

    for char, count in sorted(frequency.items()):
        print(repr(char), ":", count)

    # Build Huffman Tree
    root = build_huffman_tree(text)

    # Generate Standard Huffman Codes
    standard_codes = generate_codes(root)

    print("\nSTANDARD HUFFMAN CODES")

    for char, code in sorted(standard_codes.items()):
        print(repr(char), ":", code)

    # Get code lengths
    lengths = get_code_lengths(root)

    print("\nHUFFMAN CODE LENGTHS")

    for char, length in sorted(lengths.items()):
        print(repr(char), ":", length)

    # Generate Canonical Codes
    canonical_codes = generate_canonical_codes(lengths)

    print("\nCANONICAL HUFFMAN CODES")

    for char, code in sorted(canonical_codes.items()):
        print(repr(char), ":", code)

    # Entropy Screening
    screening = entropy_screening(text, lengths)

    print("\nENTROPY SCREENING")
    print("Original Size:", screening["original_bits"], "bits")
    print("Encoded Payload:",
          screening["estimated_payload_bits"], "bits")
    print("Estimated Header:",
          screening["estimated_header_bits"], "bits")
    print("Estimated Total:",
          screening["estimated_total_bits"], "bits")
    print("Decision:", screening["decision"])

    # Canonical Encoding
    start_time = time.perf_counter()

    encoded_data = canonical_encode(text, canonical_codes)

    encoding_time = time.perf_counter() - start_time

    print("\nCANONICAL ENCODING")
    print("Encoded Length:", len(encoded_data), "bits")

    # Table-Driven Decoding
    decoder = TableDrivenDecoder(canonical_codes)

    start_time = time.perf_counter()

    decoded_text = decoder.decode(encoded_data)

    decoding_time = time.perf_counter() - start_time

    print("\nTABLE-DRIVEN DECODING")
    print("Decoded Text:")
    print(decoded_text)

    # Verification
    print("\nVERIFICATION")

    if decoded_text == text:
        print("SUCCESS! Original and decoded text are identical.")
    else:
        print("FAILED! Text mismatch.")

    print("\nPERFORMANCE MEASUREMENTS")
    print("Encoding Time:", round(encoding_time, 8), "seconds")
    print("Decoding Time:", round(decoding_time, 8), "seconds")

    print("=" * 65)


# Main Program
print("=" * 65)
print("       OPTIMIZED CANONICAL HUFFMAN FRAMEWORK")
print("              DATASET-BASED TESTING")
print("=" * 65)

for filename in DATASET_FILES:

    filepath = os.path.join(DATASET_FOLDER, filename)

    if os.path.exists(filepath):
        process_dataset(filename)
    else:
        print("\nDataset file not found:", filepath)

print("\nALL DATASET TESTS COMPLETED.")
