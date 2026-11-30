import time
import tracemalloc
import csv
import io
import contextlib
import matplotlib.pyplot as plt

from pathlib import Path
from huffman import (
    build_huffman_tree,
    generate_codes,
    encode_text,
    decode_text
)
from canonical import (
    get_code_lengths,
    generate_canonical_codes,
    canonical_encode
)
from decoder import TableDrivenDecoder


TRIALS = 100
INPUT_SIZES = [100, 500, 1000, 5000, 10000]

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "comparative_results"
OUTPUT_DIR.mkdir(exist_ok=True)


def average_time(function, *args):

    start = time.perf_counter()

    for _ in range(TRIALS):
        function(*args)

    end = time.perf_counter()

    return (end - start) / TRIALS


def measure_memory(function):

    tracemalloc.start()

    try:
        result = function()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    return result, peak / 1024


def standard_pipeline(text):

    with contextlib.redirect_stdout(io.StringIO()):
        root = build_huffman_tree(text)

    codes = generate_codes(root)
    encoded = encode_text(text, codes)
    decoded = decode_text(encoded, root)

    return decoded


def canonical_pipeline(text):

    with contextlib.redirect_stdout(io.StringIO()):
        root = build_huffman_tree(text)

    lengths = get_code_lengths(root)
    codes = generate_canonical_codes(lengths)

    encoded = canonical_encode(text, codes)

    decoder = TableDrivenDecoder(codes)
    decoded = decoder.decode(encoded)

    return decoded


def compare_algorithms(text):

    with contextlib.redirect_stdout(io.StringIO()):
        root = build_huffman_tree(text)

    standard_codes = generate_codes(root)

    lengths = get_code_lengths(root)
    canonical_codes = generate_canonical_codes(lengths)

    standard_encoded = encode_text(
        text, standard_codes
    )

    canonical_encoded = canonical_encode(
        text, canonical_codes
    )

    decoder = TableDrivenDecoder(canonical_codes)

    # Encoding time
    standard_encoding = average_time(
        encode_text, text, standard_codes
    )

    canonical_encoding = average_time(
        canonical_encode, text, canonical_codes
    )

    # Decoding time
    standard_decoding = average_time(
        decode_text, standard_encoded, root
    )

    canonical_decoding = average_time(
        decoder.decode, canonical_encoded
    )

    # Complete pipeline peak memory
    standard_output, standard_memory = measure_memory(
        lambda: standard_pipeline(text)
    )

    canonical_output, canonical_memory = measure_memory(
        lambda: canonical_pipeline(text)
    )

    # Throughput in MB per second
    size_mb = len(text.encode("utf-8")) / 1_000_000

    standard_throughput = size_mb / standard_decoding
    canonical_throughput = size_mb / canonical_decoding

    standard_enc_throughput = size_mb / standard_encoding
    canonical_enc_throughput = size_mb / canonical_encoding

    verified = (
        standard_output == text
        and canonical_output == text
    )

    return {
        "input_size": len(text),
        "standard_encoding": standard_encoding,
        "canonical_encoding": canonical_encoding,
        "standard_decoding": standard_decoding,
        "canonical_decoding": canonical_decoding,
        "standard_memory": standard_memory,
        "canonical_memory": canonical_memory,
        "standard_payload": len(standard_encoded),
        "canonical_payload": len(canonical_encoded),
        "standard_throughput": standard_throughput,
        "canonical_throughput": canonical_throughput,
        "standard_enc_throughput": standard_enc_throughput,
        "canonical_enc_throughput": canonical_enc_throughput,
        "verification": verified
    }


def display_result(result):

    print("\n" + "=" * 65)

    print("INPUT SIZE:",
          result["input_size"], "characters")

    print("=" * 65)

    print("\nENCODING TIME")

    print(
        f"Standard Huffman : "
        f"{result['standard_encoding']:.8f} seconds"
    )

    print(
        f"Canonical Huffman: "
        f"{result['canonical_encoding']:.8f} seconds"
    )

    print("\nDECODING TIME")

    print(
        f"Standard Huffman : "
        f"{result['standard_decoding']:.8f} seconds"
    )

    print(
        f"Canonical Huffman: "
        f"{result['canonical_decoding']:.8f} seconds"
    )

    print("\nPEAK MEMORY CONSUMPTION")

    print(
        f"Standard Huffman : "
        f"{result['standard_memory']:.4f} KiB"
    )

    print(
        f"Canonical Huffman: "
        f"{result['canonical_memory']:.4f} KiB"
    )

    print("\nENCODED PAYLOAD")

    print(
        "Standard Huffman :",
        result["standard_payload"], "bits"
    )

    print(
        "Canonical Huffman:",
        result["canonical_payload"], "bits"
    )

    print("\nENCODING THROUGHPUT")

    print(
        f"Standard Huffman : "
        f"{result['standard_enc_throughput']:.4f} MB/s"
    )

    print(
        f"Canonical Huffman: "
        f"{result['canonical_enc_throughput']:.4f} MB/s"
    )

    print("\nDECODING THROUGHPUT")

    print(
        f"Standard Huffman : "
        f"{result['standard_throughput']:.4f} MB/s"
    )

    print(
        f"Canonical Huffman: "
        f"{result['canonical_throughput']:.4f} MB/s"
    )

    print("\nLOSSLESS VERIFICATION:",
          "SUCCESS" if result["verification"]
          else "FAILED")


def generate_graph(
    results,
    standard_key,
    canonical_key,
    title,
    ylabel,
    filename
):

    sizes = [r["input_size"] for r in results]

    standard_values = [
        r[standard_key] for r in results
    ]

    canonical_values = [
        r[canonical_key] for r in results
    ]

    plt.figure(figsize=(10, 6))

    plt.plot(
        sizes,
        standard_values,
        marker="o",
        label="Standard Huffman"
    )

    plt.plot(
        sizes,
        canonical_values,
        marker="s",
        label="Canonical Huffman"
    )

    plt.xlabel("Input Size (Characters)")
    plt.ylabel(ylabel)
    plt.title(title)

    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / filename,
        dpi=300
    )

    plt.close()


def main():

    print("=" * 65)
    print("STANDARD VS CANONICAL HUFFMAN")
    print("COMPARATIVE PERFORMANCE ANALYSIS")
    print("=" * 65)

    print("Number of trials:", TRIALS)

    sample = (
        BASE_DIR / "datasets" / "sample_text.txt"
    ).read_text(encoding="utf-8")

    results = []

    for size in INPUT_SIZES:

        repetitions = (
            size + len(sample) - 1
        ) // len(sample)

        text = (sample * repetitions)[:size]

        result = compare_algorithms(text)

        results.append(result)

        display_result(result)

    # Save experimental results
    csv_file = OUTPUT_DIR / "comparison_results.csv"

    with open(
        csv_file, "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    # Generate performance graphs

    generate_graph(
        results,
        "standard_encoding",
        "canonical_encoding",
        "Encoding Time Comparison",
        "Encoding Time (seconds)",
        "encoding_comparison.png"
    )

    generate_graph(
        results,
        "standard_decoding",
        "canonical_decoding",
        "Decoding Time Comparison",
        "Decoding Time (seconds)",
        "decoding_comparison.png"
    )

    generate_graph(
        results,
        "standard_memory",
        "canonical_memory",
        "Peak Memory Consumption Comparison",
        "Peak Memory (KiB)",
        "memory_comparison.png"
    )

    generate_graph(
        results,
        "standard_throughput",
        "canonical_throughput",
        "Decoding Throughput Comparison",
        "Throughput (MB/s)",
        "throughput_comparison.png"
    )

    generate_graph(
        results,
        "standard_enc_throughput",
        "canonical_enc_throughput",
        "Encoding Throughput Comparison",
        "Throughput (MB/s)",
        "encoding_throughput.png"
    )

    print("\n" + "=" * 65)
    print("ALL COMPARATIVE EXPERIMENTS COMPLETED")
    print("CSV file and graphs saved in:")
    print(OUTPUT_DIR)
    print("=" * 65)


if __name__ == "__main__":
    main()