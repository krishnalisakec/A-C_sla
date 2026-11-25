
import os

# Create datasets folder if it does not exist
os.makedirs("datasets", exist_ok=True)

# Dataset contents
datasets = {
    "low_entropy.txt": (
        "A" * 100 +
        "B" * 5 +
        "C" * 3 +
        "D" * 2
    ),

    "medium_entropy.txt": (
        "A" * 60 +
        "B" * 20 +
        "C" * 10 +
        "D" * 5 +
        "E" * 5
    ),

    "high_entropy.txt": (
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "ZYXWVUTSRQPONMLKJIHGFEDCBA"
        "QWERTYUIOPASDFGHJKLZXCVBNM"
    )
}

# Create and write dataset files
for filename, content in datasets.items():

    filepath = os.path.join("datasets", filename)

    with open(filepath, "w", encoding="utf-8") as file:
        file.write(content)

    print(filename, "created successfully!")

print("\nAll datasets created successfully!")
