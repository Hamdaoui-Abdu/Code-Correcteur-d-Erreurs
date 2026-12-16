
def encode_text(text):
    """Convertit le texte en une séquence binaire UTF-8."""
    data = text.encode("utf-8")

    binary = ''.join(format(byte, '08b') for byte in data)

    return binary


def decode_text(binary):
    """Reconstruit le texte depuis la séquence binaire."""
    if len(binary) % 8 != 0:
        raise ValueError("La longueur binaire doit être un multiple de 8.")

    data = bytes(
        int(binary[i:i + 8], 2)
        for i in range(0, len(binary), 8)
    )

    return data.decode("utf-8")


if __name__ == "__main__":
    original_text = "Bonjour, bienvenue dans notre projet !"

    encoded = encode_text(original_text)
    decoded = decode_text(encoded)

    print("Texte original :", original_text)
    print("Code binaire   :", encoded)
    print("Texte décodé   :", decoded)
    print("Vérification   :", original_text == decoded)
