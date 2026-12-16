
import os
import shutil
import zipfile

from src.huffman import compress, save_compressed, save_metadata, decompress_file
from src.crypto import encrypt_file, decrypt_file


# 1. Nettoyer les anciens résultats
if os.path.exists("results"):
    shutil.rmtree("results")

os.makedirs("results")


# 2. Lire le texte original
with open("documents/texte_original.txt", "rb") as file:
    original = file.read()


# 3. Compression Huffman
print("\n===== COMPRESSION HUFFMAN =====")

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

print("Compression terminée.")
print("Taille originale :", len(original) * 8, "bits")
print("Taille compressée :", len(compressed), "bits")


# 4. Regrouper les fichiers dans une archive ZIP
print("\n===== CREATION DU PACKAGE =====")

with zipfile.ZipFile("results/package.zip", "w") as archive:
    archive.write("results/texte_compresse.bin", "texte_compresse.bin")
    archive.write("results/metadata.json", "metadata.json")

print("Package créé : results/package.zip")


# 5. Chiffrement AES-128-GCM
print("\n===== CHIFFREMENT AES-128-GCM =====")

encrypt_file(
    "results/package.zip",
    "results/texte_chiffre.bin",
    "results/cle_aes.bin"
)


# 6. Déchiffrement AES-128-GCM
print("\n===== DECHIFFREMENT AES-128-GCM =====")

decrypt_file(
    "results/texte_chiffre.bin",
    "results/package_dechiffre.zip",
    "results/cle_aes.bin"
)


# 7. Extraction du package
print("\n===== EXTRACTION DU PACKAGE =====")

with zipfile.ZipFile("results/package_dechiffre.zip", "r") as archive:
    archive.extractall("results/extraction")

print("Extraction terminée.")


# 8. Décompression Huffman
print("\n===== DECOMPRESSION HUFFMAN =====")

reconstructed = decompress_file(
    "results/extraction/texte_compresse.bin",
    "results/extraction/metadata.json"
)

with open("results/texte_reconstruit_final.txt", "wb") as file:
    file.write(reconstructed)


# 9. Vérification finale
print("\n===== VERIFICATION FINALE =====")

print("Reconstruction finale correcte :", reconstructed == original)
