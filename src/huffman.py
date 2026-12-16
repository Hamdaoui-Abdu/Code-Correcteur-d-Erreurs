import json
import heapq
from collections import Counter


class Node:
    def __init__(self, symbol, frequency):
        self.symbol = symbol
        self.frequency = frequency
        self.left = None
        self.right = None

    def __lt__(self, other):
        return self.frequency < other.frequency


def build_tree(data):
    if not data:
        raise ValueError("Les données sont vides.")

    frequencies = Counter(data)
    heap = []

    for symbol, frequency in frequencies.items():
        node = Node(symbol, frequency)
        heapq.heappush(heap, node)

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)

        parent = Node(None, left.frequency + right.frequency)
        parent.left = left
        parent.right = right

        heapq.heappush(heap, parent)

    return heap[0]


def generate_codes(root):
    codes = {}

    def traverse(node, code):
        if node.symbol is not None:
            codes[node.symbol] = code if code else "0"
            return

        traverse(node.left, code + "0")
        traverse(node.right, code + "1")

    traverse(root, "")
    return codes


def compress(data):
    root = build_tree(data)
    codes = generate_codes(root)

    compressed = ''.join(codes[symbol] for symbol in data)

    return compressed, root, codes


def save_compressed(compressed, filename):
    # Ajouter des zeros pour obtenir un multiple de 8 bits
    padding = (8 - len(compressed) % 8) % 8
    compressed += "0" * padding

    # Convertir chaque groupe de 8 bits en un octet
    data = bytes(
        int(compressed[i:i + 8], 2)
        for i in range(0, len(compressed), 8)
    )

    with open(filename, "wb") as file:
        file.write(data)

    return padding
    

def save_metadata(data, compressed, padding, filename):
    # Calculer les frequences des octets
    frequencies = Counter(data)

    # Preparer les informations necessaires a la decompression
    metadata = {
        "frequencies": {
            str(symbol): frequency
            for symbol, frequency in frequencies.items()
        },
        "bit_length": len(compressed),
        "padding": padding,
        "original_size": len(data)
    }

    # Sauvegarder les metadonnees au format JSON
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(metadata, file)


def load_metadata(filename):
    # Lire les metadonnees
    with open(filename, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    # Reconstruire le dictionnaire des frequences
    frequencies = {
        int(symbol): frequency
        for symbol, frequency in metadata["frequencies"].items()
    }

    # Reconstruire l'arbre Huffman
    heap = []

    for symbol, frequency in frequencies.items():
        heapq.heappush(heap, Node(symbol, frequency))

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)

        parent = Node(None, left.frequency + right.frequency)
        parent.left = left
        parent.right = right

        heapq.heappush(heap, parent)

    metadata["tree"] = heap[0]

    return metadata


def decompress(compressed, root):
    if root.symbol is not None:
        return bytes([root.symbol]) * len(compressed)

    result = bytearray()
    current = root

    for bit in compressed:
        if bit == "0":
            current = current.left
        elif bit == "1":
            current = current.right
        else:
            raise ValueError("Code binaire invalide.")

        if current.symbol is not None:
            result.append(current.symbol)
            current = root

    if current != root:
        raise ValueError("Séquence binaire incomplète.")

    return bytes(result)

def decompress_file(compressed_file, metadata_file):
    # Charger les metadonnees et reconstruire l'arbre
    metadata = load_metadata(metadata_file)
    root = metadata["tree"]

    # Lire les donnees compressees
    with open(compressed_file, "rb") as file:
        packed_data = file.read()

    # Convertir les octets en bits
    binary = ''.join(format(byte, '08b') for byte in packed_data)

    # Retirer les bits de remplissage
    binary = binary[:metadata["bit_length"]]

    # Effectuer la decompression
    if root.symbol is not None:
        reconstructed = bytes([root.symbol]) * metadata["original_size"]
    else:
        reconstructed = decompress(binary, root)

    return reconstructed




if __name__ == "__main__":
    with open("documents/texte_original.txt", "rb") as file:
        original = file.read()

    compressed, tree, codes = compress(original)
    padding = save_compressed(
    compressed,
    "results/texte_compresse.bin"
)
    save_metadata(
    original,
    compressed,
    padding,
    "results/metadata.json"
)

    reconstructed = decompress(compressed, tree)

    # Afficher le texte reconstruit
    print("\n===== TEXTE RECONSTRUIT =====")
    print(reconstructed.decode("utf-8"))

    # Sauvegarder le résultat reconstruit
    with open("results/texte_reconstruit.txt", "wb") as file:
        file.write(reconstructed)

    # Afficher les statistiques
    original_size = len(original) * 8
    compressed_size = len(compressed)

    compression_rate = (
        (original_size - compressed_size) / original_size
    ) * 100

    print("\n===== STATISTIQUES =====")
    print("Taille originale :", original_size, "bits")
    print("Taille compressee :", compressed_size, "bits")
    print("Taux de reduction : {:.2f}%".format(compression_rate))
    print("Reconstruction correcte :", reconstructed == original)
    print("Fichier reconstruit : results/texte_reconstruit.txt")
    print("Fichier compresse : results/texte_compresse.bin")
    print("Bits de remplissage :", padding)
