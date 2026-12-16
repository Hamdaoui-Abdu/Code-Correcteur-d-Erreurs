
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def encrypt_file(input_file, output_file, key_file):
    # Generer une cle AES de 128 bits
    key = AESGCM.generate_key(bit_length=128)

    # Generer un nonce aleatoire de 12 octets
    nonce = os.urandom(12)

    # Lire les donnees a chiffrer
    with open(input_file, "rb") as file:
        data = file.read()

    # Chiffrer les donnees
    aes = AESGCM(key)
    ciphertext = aes.encrypt(nonce, data, None)

    # Sauvegarder la cle
    with open(key_file, "wb") as file:
        file.write(key)

    # Sauvegarder le nonce et le texte chiffre
    with open(output_file, "wb") as file:
        file.write(nonce + ciphertext)

    print("Chiffrement terminé.")
    print("Fichier chiffré :", output_file)
    print("Cle sauvegardeé :", key_file)



def decrypt_file(input_file, output_file, key_file):
    # Lire la cle AES
    with open(key_file, "rb") as file:
        key = file.read()

    # Lire le fichier chiffre
    with open(input_file, "rb") as file:
        encrypted_data = file.read()

    # Extraire le nonce (12 premiers octets)
    nonce = encrypted_data[:12]

    # Recuperer le texte chiffre et son tag
    ciphertext = encrypted_data[12:]

    # Initialiser AES-GCM avec la cle
    aes = AESGCM(key)

    # Dechiffrer et verifier l'authenticite
    decrypted_data = aes.decrypt(nonce, ciphertext, None)

    # Sauvegarder les donnees dechiffrees
    with open(output_file, "wb") as file:
        file.write(decrypted_data)

    print("Dechiffrement termine.")
    print("Fichier dechiffre :", output_file)
