from pathlib import Path
import re
import sys

HOPP_OVER = {"_site", ".git", ".quarto", ".venv", "__pycache__"}
LAGRE = "--lagre" in sys.argv

# 1. Utvetydige titler og uttrykk (lengste fraser behandles først)
DIREKTE_LENKER = [
    ("Tilbakefall og MVG (Minimum Viable Gain)", "tilbakefall-og-mvg.qmd"),
    ("Hvordan jeg bruker KI til å forske på meg selv", "bruke-ki-til-aa-forske-paa-meg-selv.qmd"),
    ("Å bruke KI til å forske på meg selv", "bruke-ki-til-aa-forske-paa-meg-selv.qmd"),
    ("Bruke KI til å forske på meg selv", "bruke-ki-til-aa-forske-paa-meg-selv.qmd"),
    ("Mount Stupid og selvinnsikt: Dunning-Kruger-effekten", "dunning-kruger-effekten.qmd"),
    ("Mount stupid - Dunning-Kruger-effekten", "dunning-kruger-effekten.qmd"),
    ("Mount Stupid og selvinnsikt", "dunning-kruger-effekten.qmd"),
    ("Dunning-Kruger-effekten", "dunning-kruger-effekten.qmd"),
    ("Jeg vil aldri mer… følelsesregulering", "foelelsesregulering.qmd"),
    ("Jeg vil aldri mer... følelsesregulering", "foelelsesregulering.qmd"),
    ("Hvordan jeg lærte å være her og nå", "her-og-naa.qmd"),
    ("Hvordan bryte ut av pasientrollen", "bryte-ut-av-pasientrollen.qmd"),
    ("Bryte ut av pasientrollen", "bryte-ut-av-pasientrollen.qmd"),
    ("Hvordan jeg dyrker det gode", "a-dyrke-det-gode.qmd"),
    ("Å dyrke det gode", "a-dyrke-det-gode.qmd"),
    ("Å lære å trøste seg selv", "a-lre-a-trste-seg-selv.qmd"),
    ("Jeg er god nok akkurat som jeg er", "god-nok.qmd"),
    ("DID (Dissosiativ identitetsforstyrrelse)", "aa-leve-med-did.qmd"),
    ("Did (Dissosiativ identitetsforstyrrelse)", "aa-leve-med-did.qmd"),
    ("RSD (Rejection Sensitive Dysphoria)", "rsd.qmd"),
    ("RSD (Rejection Sensitive Disorder)", "rsd.qmd"),
    ("Ansiktsblindhet og afantasi", "ansiktsblindhet-og-afantasi.qmd"),
    ("Forsvarsmessig avstandstaking", "forsvarsmessig-avstandstaking.qmd"),
    ("Hva spiste jeg til frokost?", "hva-spiste-jeg-til-frokost.qmd"),
    ("Skriftlig eksamen og viljestyrke", "skriftlig-eksamen-og-viljestyrke.qmd"),
    ("Muntlig eksamen med angst", "muntlig-eksamen-med-angst.qmd"),
    ("Verktøy mot prokrastinering", "prokrastinering.qmd"),
    ("Ikke-binær og regnbueperson", "ikke-binr-og-regnbueperson.qmd"),
    ("Elektroner og iteratorer", "elektroner-og-iteratorer.qmd"),
    ("Trass eller utholdenhet", "trass-eller-utholdenhet.qmd"),
    ("Hukommelse og mestring", "hukommelse-og-mestring.qmd"),
    ("Hukommelse og Mestring", "hukommelse-og-mestring.qmd"),
    ("Livsreiser og grenser", "livsreiser-og-grenser.qmd"),
    ("Veien ut av isolasjon", "min-vei.qmd"),
    ("Den trygge sirkelen", "den-trygge-sirkelen.qmd"),
    ("Provokativ behandling", "provokativ-behandling.qmd"),
    ("Provokativ Behandling", "provokativ-behandling.qmd"),
    ("Mindset og resiliens", "mindset-og-resiliens.qmd"),
    ("Tilbakefall og MVG", "tilbakefall-og-mvg.qmd"),
    ("Operativsystem 2.0", "operativsystemet.qmd"),
    ("Ansvar for eget liv", "ansvar-for-eget-liv.qmd"),
    ("Autistisk glede", "autistisk-glede.qmd"),
    ("Hack mot gruing", "hack-mot-gruing.qmd"),
    ("Å få en stemme", "aa-faa-en-stemme.qmd"),
    ("Studieteknikk: SIR", "studieteknikk-sir.qmd"),
    ("Å bli sett", "aa-bli-sett.qmd"),
]

# 2. Korte/vanlige ord som BARE lenkes etter et tydelig henvisningsord
KONTEKST_LENKER = [
    ("Operativsystemet", "operativsystemet.qmd"),
    ("Følelsesregulering", "foelelsesregulering.qmd"),
    ("Dårlige forhold", "daarlige-forhold.qmd"),
    ("Prokrastinering", "prokrastinering.qmd"),
    ("Nevroplastisitet", "nevroplastisitet.qmd"),
    ("Offermentalitet", "offermentalitet.qmd"),
    ("Min historie", "min-historie.qmd"),
    ("Musikkterapi", "musikkterapi.qmd"),
    ("Her og nå", "her-og-naa.qmd"),
    ("Eksperten", "eksperten.qmd"),
    ("Godt lest", "godt-lest.qmd"),
    ("Min vei", "min-vei.qmd"),
    ("Min Vei", "min-vei.qmd"),
    ("Tillit", "tillit.qmd"),
    ("Søvn", "soevn.qmd"),
    ("Krav", "krav.qmd"),
    ("Håp", "hap.qmd"),
    ("Hjem", "index.qmd"),
]

# 3. Spesielle små-bokstav-henvisninger som ble funnet direkte i eksporten
SPESIAL_FRASER = [
    (
        r"(?<!\w)(lese her om hvordan jeg lærte å trøste meg selv)(?!\w)",
        r"[\1](a-lre-a-trste-seg-selv.qmd)",
        "a-lre-a-trste-seg-selv.qmd",
    ),
    (
        r"(?<!\w)(oversatt )(den trygge sirkelen her)(?!\w)",
        r"\1[\2](den-trygge-sirkelen.qmd)",
        "den-trygge-sirkelen.qmd",
    ),
    (
        r"(?<!\w)(skrevet om )(Å lære å trøste seg selv her)(?!\w)",
        r"\1[\2](a-lre-a-trste-seg-selv.qmd)",
        "a-lre-a-trste-seg-selv.qmd",
    ),
    (
        r"(?<!\w)(I )(hvordan jeg lærte å være her og nå)(?!\w)",
        r"\1[\2](her-og-naa.qmd)",
        "her-og-naa.qmd",
    ),
    (
        r"(?<!\w)(beskrevet i |alt i )(min vei)(?!\w)",
        r"\1[\2](min-vei.qmd)",
        "min-vei.qmd",
    ),
    (
        r"(?<!\w)(skrevet i )(håp)(?!\w)",
        r"\1[\2](hap.qmd)",
        "hap.qmd",
    ),
    (
        r"(?<!\w)(forske på seg selv med KI, som jeg har )(skrevet om)(?!\w)",
        r"\1[\2](bruke-ki-til-aa-forske-paa-meg-selv.qmd)",
        "bruke-ki-til-aa-forske-paa-meg-selv.qmd",
    ),
]

# Deler en linje i beskyttede biter (eksisterende lenker, bilder, HTML, kode, {attributter})
BESKYTTET = re.compile(
    r"(!?\[[^\]]*\]\([^)]*\)(?:\{[^}]*\})?|<a\b[^>]*>.*?</a>|<https?://[^>]+>|<[^>]+>|`[^`]+`|\{[^}]*\})",
    re.IGNORECASE,
)

KONTEKST_PREFIKS = (
    r"(?<![A-Za-zÆØÅæøå0-9])"
    r"(I |i |på |om |til |fra |av |med |eller |og |lese |les |artikkelen |siden |under |, )"
)

EKSTERN_URL = re.compile(r"(?<![A-Za-z0-9/@])(https?://[^\s<>()\[\]]+|www\.[^\s<>()\[\]]+)")
REST_SJEKK = re.compile(r"\b(les(?:e)?(?:\s+[a-zæøå0-9-]+){0,3}\s+her|klikk(?:e)?\s+her)\b", re.IGNORECASE)


def erstatt_i_ubeskyttet(linje, funksjon):
    deler = BESKYTTET.split(linje)
    for i in range(0, len(deler), 2):
        deler[i] = funksjon(deler[i])
    return "".join(deler)


def lenk_eksterne_urler(tekst):
    def bytt(match):
        ra_url = match.group(1)
        skilletegn = ""
        while ra_url and ra_url[-1] in ".,;:!?":
            skilletegn = ra_url[-1] + skilletegn
            ra_url = ra_url[:-1]
        if not ra_url or "ospda.com" in ra_url.lower():
            return match.group(1)
        full_url = ra_url if ra_url.lower().startswith(("http://", "https://")) else f"https://{ra_url}"
        return f"[{ra_url}]({full_url}){{target=\"_blank\"}}{skilletegn}"

    return EKSTERN_URL.sub(bytt, tekst)


def main():
    rot = Path(".")
    alle_qmd = sorted(
        fil for fil in rot.rglob("*.qmd")
        if not any(del_ in HOPP_OVER for del_ in fil.parts)
    )
    eksisterende_filer = {fil.name for fil in alle_qmd}

    totalt_endrede_linjer = 0
    totalt_endrede_filer = 0
    gjenstaende_les_her = []

    for fil in alle_qmd:
        original = fil.read_text(encoding="utf-8")
        linjer = original.splitlines(keepends=True)
        nye_linjer = []

        i_yaml = False
        i_kodeblokk = False
        fil_endringer = []

        for idx, ra_linje in enumerate(linjer):
            linjeskift = "\r\n" if ra_linje.endswith("\r\n") else ("\n" if ra_linje.endswith("\n") else "")
            linje = ra_linje[:-len(linjeskift)] if linjeskift else ra_linje
            strippet = linje.strip()

            # Hopp over YAML-toppen mellom --- og ---
            if idx == 0 and strippet == "---":
                i_yaml = True
                nye_linjer.append(ra_linje)
                continue
            if i_yaml:
                if strippet == "---":
                    i_yaml = False
                nye_linjer.append(ra_linje)
                continue

            # Hopp over kodeblokker og overskrifter
            if strippet.startswith("```"):
                i_kodeblokk = not i_kodeblokk
                nye_linjer.append(ra_linje)
                continue
            if i_kodeblokk or strippet.startswith("#"):
                nye_linjer.append(ra_linje)
                continue

            oppdatert = linje

            # Steg A: Eksterne URL-er som står som ren tekst
            oppdatert = erstatt_i_ubeskyttet(oppdatert, lenk_eksterne_urler)

            # Steg B: Spesielle små-bokstav-henvisninger
            for monster, erstatning, maal in SPESIAL_FRASER:
                if maal == fil.name or maal not in eksisterende_filer:
                    continue
                kompilert = re.compile(monster)
                oppdatert = erstatt_i_ubeskyttet(oppdatert, lambda s, c=kompilert, e=erstatning: c.sub(e, s))

            # Steg C: Utvetydige tittel-fraser
            for frase, maal in DIREKTE_LENKER:
                if maal == fil.name or maal not in eksisterende_filer:
                    continue
                kompilert = re.compile(r"(?<![A-Za-zÆØÅæøå0-9])(" + re.escape(frase) + r")(?![A-Za-zÆØÅæøå0-9])")
                oppdatert = erstatt_i_ubeskyttet(oppdatert, lambda s, c=kompilert, m=maal: c.sub(rf"[\1]({m})", s))

            # Steg D: Korte/vanlige ord kun etter henvisningsord
            for frase, maal in KONTEKST_LENKER:
                if maal == fil.name or maal not in eksisterende_filer:
                    continue
                kompilert = re.compile(KONTEKST_PREFIKS + r"(" + re.escape(frase) + r")(?![A-Za-zÆØÅæøå0-9])")
                oppdatert = erstatt_i_ubeskyttet(oppdatert, lambda s, c=kompilert, m=maal: c.sub(rf"\1[\2]({m})", s))

            if oppdatert != linje:
                fil_endringer.append((idx + 1, linje, oppdatert))

            # Sjekk om det fortsatt står igjen ulenket "les her" / "klikk her"
            ubeskyttet_tekst = " ".join(BESKYTTET.split(oppdatert)[0::2])
            for treff in REST_SJEKK.finditer(ubeskyttet_tekst):
                gjenstaende_les_her.append((fil.name, idx + 1, treff.group(0), oppdatert.strip()))

            nye_linjer.append(oppdatert + linjeskift)

        if fil_endringer:
            totalt_endrede_filer += 1
            totalt_endrede_linjer += len(fil_endringer)
            print(f"=== {fil.name} ({len(fil_endringer)} linjer) ===")
            for linjenr, for_, etter in fil_endringer:
                print(f"  Linje {linjenr}:")
                print(f"    FØR:   {for_.strip()}")
                print(f"    ETTER: {etter.strip()}\n")

            if LAGRE:
                fil.write_text("".join(nye_linjer), encoding="utf-8")

    print("-" * 60)
    if LAGRE:
        print(f"FERDIG! Lagret lenker i {totalt_endrede_linjer} linjer fordelt på {totalt_endrede_filer} filer.")
    else:
        print(f"TESTMODUS (ingen filer ble endret): Fant {totalt_endrede_linjer} linjer i {totalt_endrede_filer} filer.")
        print("Ser forslagene bra ut? Kjør da:  python fiks_lenker_ospda.py --lagre")

    if gjenstaende_les_her:
        print(f"\nObs – fant {len(gjenstaende_les_her)} gjenværende 'les her'/'klikk her' å ta en kjapp titt på:")
        for filnavn, linjenr, frase, linje in gjenstaende_les_her:
            print(f"  {filnavn} (linje {linjenr}) – «{frase}»: {linje}")
    else:
        print("\nIngen gjenværende ulenkede 'les her'-fraser funnet!")


if __name__ == "__main__":
    main()