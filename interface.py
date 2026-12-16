
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import zipfile
import shutil

from src.huffman import (
    compress,
    save_compressed,
    save_metadata,
    decompress_file
)

from src.crypto import encrypt_file, decrypt_file


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results" / "interface"

selected_file = None


# ==========================================
# SELECTION DU FICHIER
# ==========================================


def select_file():
    global selected_file

    path = filedialog.askopenfilename(
        title="Sélectionner un fichier",
        filetypes=[
            ("Tous les fichiers supportés", "*.txt *.bmp *.png *.jpg *.jpeg"),
            ("Fichiers texte", "*.txt"),
            ("Images BMP", "*.bmp"),
            ("Images PNG", "*.png"),
            ("Images JPEG", "*.jpg *.jpeg")
        ]
    )

    if path:
        selected_file = Path(path)

        file_label.config(
            text=f"Fichier sélectionné : {selected_file.name}",
            fg="#16A34A"
        )

        status_label.config(text="Fichier prêt à être traité.")
        results_text.delete("1.0", tk.END)


# ==========================================
# TRAITEMENT COMPLET
# ==========================================

def show_result(message):
    results_text.insert(tk.END, message + "\n")
    results_text.see(tk.END)
    root.update_idletasks()


def run_project():

    if selected_file is None:
        messagebox.showwarning(
            "Attention",
            "Veuillez sélectionner un fichier."
        )
        return

    try:
        run_button.config(state="disabled")
        results_text.delete("1.0", tk.END)
        status_label.config(text="Traitement en cours...", fg="#64748B")
        root.update_idletasks()

        # Nettoyer uniquement le dossier de l'interface
        if RESULTS_DIR.exists():
            shutil.rmtree(RESULTS_DIR)

        RESULTS_DIR.mkdir(parents=True)

        show_result("========================================")
        show_result("          EXECUTION DU PROJET")
        show_result("========================================\n")

        # 1. Lecture du fichier original
        status_label.config(text="Étape 1/8 : lecture du fichier...")
        show_result("[1] NUMERISATION / LECTURE BINAIRE")

        with open(selected_file, "rb") as file:
            original = file.read()

        original_size_bytes = len(original)
        original_size_bits = original_size_bytes * 8

        show_result(f"Fichier sélectionné : {selected_file.name}")
        show_result(f"Taille du fichier : {original_size_bytes} octets")
        show_result(f"Taille en bits : {original_size_bits} bits")
        show_result("Résultat : SUCCES\n")

        # 2. Compression Huffman
        status_label.config(text="Étape 2/8 : compression Huffman...")
        show_result("[2] COMPRESSION HUFFMAN")

        compressed, tree, codes = compress(original)

        compressed_file = RESULTS_DIR / "texte_compresse.bin"
        metadata_file = RESULTS_DIR / "metadata.json"

        padding = save_compressed(compressed, str(compressed_file))
        save_metadata(
            original,
            compressed,
            padding,
            str(metadata_file)
        )

        compressed_size_bits = len(compressed)
        compressed_size_bytes = compressed_file.stat().st_size
        reduction = (
            (1 - compressed_size_bits / original_size_bits) * 100
            if original_size_bits else 0
        )

        show_result(f"Taille du flux Huffman : {compressed_size_bits} bits")
        show_result(f"Taille stockée : {compressed_size_bytes} octets")
        show_result(f"Bits de remplissage : {padding}")
        show_result(f"Taux de réduction théorique : {reduction:.2f}%")
        show_result(f"Métadonnées créées : {metadata_file.name}")
        show_result("Résultat : SUCCES\n")

        # 3. Création du package ZIP
        status_label.config(text="Étape 3/8 : création du package ZIP...")
        show_result("[3] CREATION DU PACKAGE ZIP")

        package_file = RESULTS_DIR / "package.zip"

        with zipfile.ZipFile(package_file, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.write(compressed_file, arcname="texte_compresse.bin")
            archive.write(metadata_file, arcname="metadata.json")

        show_result("Fichiers ajoutés au package :")
        show_result("- texte_compresse.bin")
        show_result("- metadata.json")
        show_result(f"Taille du package ZIP : {package_file.stat().st_size} octets")
        show_result("Résultat : SUCCES\n")

        # 4. Chiffrement AES-128-GCM
        status_label.config(text="Étape 4/8 : chiffrement AES...")
        show_result("[4] CHIFFREMENT AES-128-GCM")

        encrypted_file = RESULTS_DIR / "texte_chiffre.bin"
        key_file = RESULTS_DIR / "cle_aes.bin"

        encrypt_file(
            str(package_file),
            str(encrypted_file),
            str(key_file)
        )

        show_result(f"Fichier chiffré : {encrypted_file.name}")
        show_result(f"Taille du fichier chiffré : {encrypted_file.stat().st_size} octets")
        show_result(f"Taille de la clé : {key_file.stat().st_size} octets")
        show_result("Résultat : SUCCES\n")

        # 5. Déchiffrement AES-128-GCM
        status_label.config(text="Étape 5/8 : déchiffrement AES...")
        show_result("[5] DECHIFFREMENT AES-128-GCM")

        decrypted_package = RESULTS_DIR / "package_dechiffre.zip"

        decrypt_file(
            str(encrypted_file),
            str(decrypted_package),
            str(key_file)
        )

        show_result(f"Package déchiffré : {decrypted_package.name}")
        show_result(f"Taille après déchiffrement : {decrypted_package.stat().st_size} octets")
        show_result("Authentification AES-GCM : valide")
        show_result("Résultat : SUCCES\n")

        # 6. Extraction du package ZIP
        status_label.config(text="Étape 6/8 : extraction du package...")
        show_result("[6] EXTRACTION DU PACKAGE ZIP")

        extraction_dir = RESULTS_DIR / "extraction"
        extraction_dir.mkdir()

        with zipfile.ZipFile(decrypted_package, "r") as archive:
            archive.extractall(extraction_dir)

        extracted_compressed = extraction_dir / "texte_compresse.bin"
        extracted_metadata = extraction_dir / "metadata.json"

        show_result("Fichiers extraits :")
        show_result(f"- {extracted_compressed.name} ({extracted_compressed.stat().st_size} octets)")
        show_result(f"- {extracted_metadata.name} ({extracted_metadata.stat().st_size} octets)")
        show_result("Résultat : SUCCES\n")

        # 7. Décompression Huffman
        status_label.config(text="Étape 7/8 : décompression Huffman...")
        show_result("[7] DECOMPRESSION HUFFMAN")

        reconstructed = decompress_file(
            str(extracted_compressed),
            str(extracted_metadata)
        )

        final_file = RESULTS_DIR / f"reconstruit_{selected_file.name}"

        with open(final_file, "wb") as file:
            file.write(reconstructed)

        show_result(f"Taille reconstruite : {len(reconstructed)} octets")
        show_result(f"Fichier reconstruit : {final_file.name}")
        show_result("Résultat : SUCCES\n")

        # 8. Vérification finale
        status_label.config(text="Étape 8/8 : vérification finale...")
        show_result("[8] VERIFICATION FINALE")

        success = reconstructed == original

        show_result(f"Taille originale : {len(original)} octets")
        show_result(f"Taille reconstruite : {len(reconstructed)} octets")
        show_result(
            "Comparaison du contenu : "
            + ("IDENTIQUE" if success else "DIFFERENT")
        )

        show_result("\n========================================")
        show_result(
            "RECONSTRUCTION FINALE : "
            + ("REUSSIE" if success else "ECHEC")
        )
        show_result("========================================")

        if success:
            status_label.config(
                text="Toutes les opérations sont terminées avec succès !",
                fg="#16A34A"
            )
            messagebox.showinfo(
                "Succès",
                "Toutes les opérations sont terminées.\n"
                "Le fichier original a été correctement reconstruit."
            )
        else:
            status_label.config(
                text="Échec de la vérification finale.",
                fg="#DC2626"
            )
            messagebox.showerror(
                "Échec",
                "Le fichier reconstruit est différent de l'original."
            )

    except Exception as error:
        status_label.config(
            text="Une erreur est survenue.",
            fg="#DC2626"
        )
        show_result(f"ERREUR : {error}")
        messagebox.showerror("Erreur de traitement", str(error))

    finally:
        run_button.config(state="normal")


# ==========================================
# INTERFACE GRAPHIQUE
# ==========================================

root = tk.Tk()

root.title("Code Correcteur - Huffman & AES")
root.geometry("800x680")
root.resizable(False, False)
root.configure(bg="#F1F5F9")


# Style des boutons
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TButton",
    font=("Arial", 11),
    padding=9
)


# Titre
title = tk.Label(
    root,
    text="CODE CORRECTEUR",
    font=("Arial", 25, "bold"),
    bg="#F1F5F9",
    fg="#1E293B"
)
title.pack(pady=(25, 5))


subtitle = tk.Label(
    root,
    text="Numérisation | Compression Huffman | Chiffrement AES-128-GCM",
    font=("Arial", 10),
    bg="#F1F5F9",
    fg="#64748B"
)
subtitle.pack(pady=(0, 20))


# Conteneur principal
main_frame = tk.Frame(
    root,
    bg="white",
    padx=25,
    pady=20
)

main_frame.pack(
    padx=35,
    fill="both",
    expand=True
)


# Sélection du fichier
section_title = tk.Label(
    main_frame,
    text="1. Sélection du fichier",
    font=("Arial", 13, "bold"),
    bg="white",
    fg="#1E293B"
)
section_title.pack(anchor="w", pady=(0, 10))


select_button = ttk.Button(
    main_frame,
    text="Parcourir les fichiers",
    command=select_file
)
select_button.pack(anchor="w")


file_label = tk.Label(
    main_frame,
    text="Aucun fichier sélectionné",
    font=("Arial", 10),
    bg="white",
    fg="#64748B"
)
file_label.pack(anchor="w", pady=10)


# Bouton de traitement
section_title2 = tk.Label(
    main_frame,
    text="2. Exécution du traitement complet",
    font=("Arial", 13, "bold"),
    bg="white",
    fg="#1E293B"
)
section_title2.pack(anchor="w", pady=(15, 10))


run_button = ttk.Button(
    main_frame,
    text="LANCER LE PROJET",
    command=run_project
)
run_button.pack(fill="x", pady=5)


# État du traitement
status_label = tk.Label(
    main_frame,
    text="En attente d'un fichier...",
    font=("Arial", 10, "bold"),
    bg="white",
    fg="#64748B"
)
status_label.pack(pady=12)


# Résultats
section_title3 = tk.Label(
    main_frame,
    text="3. Résultats",
    font=("Arial", 13, "bold"),
    bg="white",
    fg="#1E293B"
)
section_title3.pack(anchor="w", pady=(5, 8))


results_text = tk.Text(
    main_frame,
    height=13,
    width=80,
    font=("DejaVu Sans Mono", 9),
    bg="#F8FAFC",
    fg="#334155",
    relief="flat",
    padx=10,
    pady=10
)

results_text.pack(fill="both", expand=True)


# Pied de page
footer = tk.Label(
    root,
    text="Mini-projet Python | Huffman + AES-128-GCM",
    font=("Arial", 9),
    bg="#F1F5F9",
    fg="#94A3B8"
)

footer.pack(pady=12)


# Lancement
root.mainloop()
