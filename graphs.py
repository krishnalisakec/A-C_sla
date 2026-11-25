
import os
import time
import matplotlib.pyplot as plt

from collections import Counter

from huffman import build_huffman_tree
from canonical import (
    get_code_lengths,
    generate_canonical_codes,
    canonical_encode
)
from decoder import TableDrivenDecoder


# Dataset folder
DATASET_FOLDER = "datasets"

# Dataset names
DATASETS = [
    "low_entropy.txt",
    "medium_entropy.txt",
    "high_entropy.txt",
    "sample_text.txt"
]

# Number of performance trials
TRIALS = 100

# Store results
names = []
compression_ratios = []
space_savings = []
encoding_times = []
decoding_times = []


print("=" * 65)
print("OPTIMIZED CANONICAL HUFFMAN FRAMEWORK")
print("GRAPHICAL RESULT ANALYSIS")
print("=" * 65)


for filename in DATASETS:

    filepath = os.path.join(DATASET_FOLDER, filename)

    if not os.path.exists(filepath):
        print("Dataset not found:", filepath)
        continue

    with open(filepath, "r", encoding="utf-8") as file:
        text = file.read()

    if not text:
        print("Empty dataset:", filename)
        continue

    print("\nProcessing:", filename)

    # Build Huffman tree and canonical codes
    root = build_huffman_tree(text)
    lengths = get_code_lengths(root)
    codes = generate_canonical_codes(lengths)

    # Encode text
    encoded_data = canonical_encode(text, codes)

    # Calculate compression metrics
    frequencies = Counter(text)

    original_bits = len(text) * 8

    payload_bits = sum(
        frequencies[symbol] * len(codes[symbol])
        for symbol in frequencies
    )

    header_bits = len(frequencies) * 16

    estimated_huffman_bits = payload_bits + header_bits

    if estimated_huffman_bits < original_bits:
        selected_bits = estimated_huffman_bits
    else:
        selected_bits = original_bits

    compression_ratio = original_bits / selected_bits

    space_saving = (
        (original_bits - selected_bits) / original_bits
    ) * 100

    # Create decoder
    decoder = TableDrivenDecoder(codes)

    # Warm-up
    decoded_text = decoder.decode(encoded_data)

    if decoded_text != text:
        print("Verification failed:", filename)
        continue

    # Measure encoding and decoding time
    encode_total = 0
    decode_total = 0

    for _ in range(TRIALS):

        start = time.perf_counter()
        encoded = canonical_encode(text, codes)
        end = time.perf_counter()

        encode_total += end - start

        start = time.perf_counter()
        decoded = decoder.decode(encoded)
        end = time.perf_counter()

        decode_total += end - start

        if decoded != text:
            raise ValueError(
                "Decoding verification failed for " + filename
            )

    avg_encoding = encode_total / TRIALS
    avg_decoding = decode_total / TRIALS

    # Store results
    names.append(filename.replace(".txt", ""))

    compression_ratios.append(compression_ratio)
    space_savings.append(space_saving)
    encoding_times.append(avg_encoding)
    decoding_times.append(avg_decoding)

    print("Compression Ratio:", round(compression_ratio, 2), ":1")
    print("Space Saving:", round(space_saving, 2), "%")
    print("Average Encoding Time:", avg_encoding, "seconds")
    print("Average Decoding Time:", avg_decoding, "seconds")
    print("Verification: SUCCESS")


# Stop if no dataset was processed
if not names:
    print("\nNo valid datasets found.")
    raise SystemExit


# Graph 1: Compression Ratio
plt.figure(figsize=(9, 5))
plt.bar(names, compression_ratios)
plt.title("Compression Ratio Across Datasets")
plt.xlabel("Datasets")
plt.ylabel("Compression Ratio")
plt.tight_layout()
plt.savefig("compression_ratio.png")
plt.show()


# Graph 2: Space Saving
plt.figure(figsize=(9, 5))
plt.bar(names, space_savings)
plt.title("Space Saving Percentage Across Datasets")
plt.xlabel("Datasets")
plt.ylabel("Space Saving (%)")
plt.tight_layout()
plt.savefig("space_saving.png")
plt.show()


# Graph 3: Encoding Time
plt.figure(figsize=(9, 5))
plt.bar(names, encoding_times)
plt.title("Average Encoding Time Across Datasets")
plt.xlabel("Datasets")
plt.ylabel("Encoding Time (seconds)")
plt.tight_layout()
plt.savefig("encoding_time.png")
plt.show()


# Graph 4: Decoding Time
plt.figure(figsize=(9, 5))
plt.bar(names, decoding_times)
plt.title("Average Decoding Time Across Datasets")
plt.xlabel("Datasets")
plt.ylabel("Decoding Time (seconds)")
plt.tight_layout()
plt.savefig("decoding_time.png")
plt.show()


print("\n" + "=" * 65)
print("GRAPH GENERATION COMPLETED")
print("Four graph images saved in the project folder.")
print("=" * 65)
