from pathlib import Path
import shutil
from PIL import Image, ImageOps

# === INNSTILLINGER ===
BILDE_MAPPE = Path("images")
BACKUP_MAPPE = Path("images_backup")

# Maks bredde i piksler (høyden skaleres automatisk i riktig forhold)
MAKS_BREDDE_VANLIG = 1600
MAKS_BREDDE_HEADER = 1920

# Kvalitet for JPG/WebP (82–85 gir skarpe bilder og svært små filer)
BILDEKVALITET = 84

# Sett til False hvis du vil beholde .png-filer som .png uansett
KONVERTER_PNG_TIL_JPG = True

STOTTEDE_ENDELSER = {".jpg", ".jpeg", ".png", ".webp"}


def har_ekte_gjennomsiktighet(img: Image.Image) -> bool:
    """Sjekker om bildet faktisk har gjennomsiktige piksler (ikke bare en tom RGBA-kanal)."""
    if img.mode in ("RGBA", "LA"):
        alpha_min, _ = img.getchannel("A").getextrema()
        return alpha_min < 255
    if img.mode == "P" and "transparency" in img.info:
        rgba = img.convert("RGBA")
        alpha_min, _ = rgba.getchannel("A").getextrema()
        return alpha_min < 255
    return False


def lag_trygg_backup(bilde_sti: Path) -> None:
    """Kopierer originalen til images_backup/ kun hvis den ikke allerede er sikkerhetskopiert."""
    BACKUP_MAPPE.mkdir(exist_ok=True)
    backup_sti = BACKUP_MAPPE / bilde_sti.name
    if not backup_sti.exists():
        shutil.copy2(bilde_sti, backup_sti)


def krymp_bilder() -> None:
    if not BILDE_MAPPE.exists():
        print(f"Finner ikke mappen '{BILDE_MAPPE}'. Sjekk at terminalen står i ospda-mappen!")
        return

    bilde_filer = sorted(
        sti
        for sti in BILDE_MAPPE.iterdir()
        if sti.is_file() and sti.suffix.lower() in STOTTEDE_ENDELSER
    )

    if not bilde_filer:
        print(f"Fant ingen bildefiler i '{BILDE_MAPPE}/'.")
        return

    totalt_for = 0
    totalt_etter = 0
    konverterte_filer = []

    print(f"\nBehandler {len(bilde_filer)} bilde(r) i '{BILDE_MAPPE}/'...")
    print(f"(Originaler lagres trygt i '{BACKUP_MAPPE}/')\n")
    print(f"{'Filnavn':<34} {'Før':>9} {'Etter':>9} {'Spart':>8}  {'Oppløsning'}")
    print("-" * 78)

    for sti in bilde_filer:
        str_for = sti.stat().st_size
        totalt_for += str_for

        # 1. Ta backup av urørt original først
        lag_trygg_backup(sti)

        # 2. Åpne bildet i minnet og lukk filen med én gang (trygt på Windows)
        with Image.open(sti) as ra_bilde:
            img = ImageOps.exif_transpose(ra_bilde)
            img.load()

        # 3. Skaler ned proporsjonalt hvis bildet er bredere enn maksgrensen
        maks_bredde = (
            MAKS_BREDDE_HEADER
            if "header" in sti.stem.lower()
            else MAKS_BREDDE_VANLIG
        )
        if img.width > maks_bredde:
            skala = maks_bredde / img.width
            ny_hoyde = round(img.height * skala)
            img = img.resize((maks_bredde, ny_hoyde), Image.Resampling.LANCZOS)

        endelse = sti.suffix.lower()
        er_gjennomsiktig = har_ekte_gjennomsiktighet(img)

        # 4. Velg beste format og lagre komprimert utgave
        if endelse in {".jpg", ".jpeg"}:
            if img.mode != "RGB":
                img = img.convert("RGB")
            mal_sti = sti
            img.save(
                mal_sti,
                format="JPEG",
                quality=BILDEKVALITET,
                optimize=True,
                progressive=True,
            )

        elif endelse == ".png" and KONVERTER_PNG_TIL_JPG and not er_gjennomsiktig:
            if img.mode != "RGB":
                img = img.convert("RGB")
            mal_sti = sti.with_suffix(".jpg")
            img.save(
                mal_sti,
                format="JPEG",
                quality=BILDEKVALITET,
                optimize=True,
                progressive=True,
            )
            # Fjern den gamle .png-filen i images/ (originalen ligger trygt i images_backup/)
            if mal_sti != sti:
                sti.unlink()
                konverterte_filer.append((sti.name, mal_sti.name))

        elif endelse == ".png":
            mal_sti = sti
            img.save(mal_sti, format="PNG", optimize=True, compress_level=9)

        elif endelse == ".webp":
            mal_sti = sti
            img.save(mal_sti, format="WEBP", quality=BILDEKVALITET, method=6)

        str_etter = mal_sti.stat().st_size
        totalt_etter += str_etter
        spart_prosent = (1 - str_etter / str_for) * 100 if str_for > 0 else 0

        print(
            f"{mal_sti.name:<34} "
            f"{str_for / 1024:>6.1f} KB "
            f"{str_etter / 1024:>6.1f} KB "
            f"{spart_prosent:>6.1f}%  "
            f"{img.width}x{img.height} px"
        )

    totalt_spart = (1 - totalt_etter / totalt_for) * 100 if totalt_for > 0 else 0
    print("-" * 78)
    print(
        f"FERDIG! Totalt: {totalt_for / (1024 * 1024):.2f} MB -> "
        f"{totalt_etter / (1024 * 1024):.2f} MB ({totalt_spart:.1f}% spart)."
    )

    if konverterte_filer:
        print("\nMerk: Disse bildene ble konvertert fra PNG til JPG for mye raskere lasting:")
        for gammel, ny in konverterte_filer:
            print(f"  - {gammel} -> {ny}")
        print("Sjekk at lenkene i styles.css, index.qmd og _quarto.yml bruker .jpg.")


if __name__ == "__main__":
    krymp_bilder()