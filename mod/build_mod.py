import pathlib
import zipfile


ROOT = pathlib.Path(__file__).resolve().parent
PACKAGE_DIR = ROOT / "mon_petit_internat"
OUTPUT = ROOT / "MonPetitInternat.ts4script"


def main():
    with zipfile.ZipFile(str(OUTPUT), "w", zipfile.ZIP_DEFLATED) as archive:
        for source in sorted(PACKAGE_DIR.glob("*.py")):
            archive.write(str(source), "mon_petit_internat/" + source.name)
    print("Créé: {}".format(OUTPUT))


if __name__ == "__main__":
    main()

