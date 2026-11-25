
import os
import time
from collections import Counter

from huffman import build_huffman_tree
from canonical import (
    get_code_lengths,
    generate_canonical_codes,
    canonical_encode
)
from decoder import TableDrivenDecoder


# Configuration
DATASET_FOLDER = "datasets"

DATASET_FILES = [
    "low_entropy.txt",
    "medium_entropy.txt",
    "high_entropy.txt",
    "sample_text.txt"
]

NUMBER_OF_TRIALS = 100


def benchmark_dataset(filename):

    filepath = os.path.join(DATASET_FOLDER, filename)

    if not os.path.exists(filepath):
        print(f"\nDataset not found: {filename}")
        return

    # Read dataset
    with open(filepath, "r", encoding="utf-8") as file:
        text = file.read()

    if not text:
        print(f"\nDataset is empty: {filename}")
        return

    # Build Huffman tree
    root = build_huffman_tree(text)

    # Generate canonical codes
    code_lengths = get_code_lengths(root)
    canonical_codes = generate_canonical_codes(code_lengths)

    decoder = TableDrivenDecoder(canonical_codes)

    # Calculate frequency
    frequencies = Counter(text)

    # Calculate original size
    original_bits = len(text) * 8

    # Calculate encoded payload size
    payload_bits = sum(
        frequencies[character] * code_lengths[character]
        for character in frequencies
    )

    # Simplified header estimate
    header_bits = len(frequencies) * 16

    # Estimated compressed size
    estimated_total_bits = payload_bits + header_bits

    # Decide whether to compress or store raw data
    if estimated_total_bits < original_bits:
        selected_size = estimated_total_bits
        decision = "HUFFMAN COMPRESSION"
    else:
        selected_size = original_bits
        decision = "RAW STORAGE"

    # Calculate compression ratio
    compression_ratio = original_bits / selected_size

    # Calculate space saving
    space_saving = (
        (original_bits - selected_size) / original_bits
    ) * 100

    # Warm-up and verification
    encoded_data = canonical_encode(text, canonical_codes)
    decoded_text = decoder.decode(encoded_data)

    if decoded_text != text:
        print("Verification failed!")
        return

    # Performance measurements
    encoding_times = []
    decoding_times = []

    for trial in range(NUMBER_OF_TRIALS):

        # Encoding time
        start_time = time.perf_counter()
        encoded_data = canonical_encode(text, canonical_codes)
        end_time = time.perf_counter()

        encoding_times.append(end_time - start_time)

        # Decoding time
        start_time = time.perf_counter()
        decoded_text = decoder.decode(encoded_data)
        end_time = time.perf_counter()

        decoding_times.append(end_time - start_time)

        if decoded_text != text:
            print("Verification failed!")
            return

    # Average execution times
    average_encoding = sum(encoding_times) / NUMBER_OF_TRIALS
    average_decoding = sum(decoding_times) / NUMBER_OF_TRIALS

    # Display results
    print("\n" + "=" * 65)
    print("DATASET:", filename)
    print("=" * 65)

    print("\nCOMPRESSION ANALYSIS")
    print("Original Size:", original_bits, "bits")
    print("Encoded Payload:", payload_bits, "bits")
    print("Estimated Header:", header_bits, "bits")
    print("Estimated Huffman Total:", estimated_total_bits, "bits")
    print("Storage Decision:", decision)
    print("Selected Storage Size:", selected_size, "bits")

    print(f"Compression Ratio: {compression_ratio:.2f}:1")
    print(f"Space Saving: {space_saving:.2f}%")

    print("\nPERFORMANCE BENCHMARKING")
    print("Number of Trials:", NUMBER_OF_TRIALS)
    print(f"Average Encoding Time: {average_encoding:.8f} seconds")
    print(f"Average Decoding Time: {average_decoding:.8f} seconds")

    print("\nVERIFICATION")
    print("SUCCESS! Original and decoded text are identical.")

    print("=" * 65)


def run_benchmark():

    print("=" * 65)
    print("OPTIMIZED CANONICAL HUFFMAN FRAMEWORK")
    print("COMPRESSION RATIO AND SPACE SAVING ANALYSIS")
    print("=" * 65)

    for filename in DATASET_FILES:
        benchmark_dataset(filename)

    print("\nALL DATASET ANALYSIS COMPLETED.")


if __name__ == "__main__":
    run_benchmark()
