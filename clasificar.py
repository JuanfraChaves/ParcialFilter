from pathlib import Path
import shutil
import fitz
from openai import OpenAI

client = OpenAI(
    api_key=""
)

from zipfile import ZipFile

zips = list(Path(".").glob("*.zip"))

if len(zips) == 0:
    raise Exception("No se encontró ningún archivo ZIP.")

if len(zips) > 1:
    raise Exception(
        f"Se encontraron varios ZIPs: {[z.name for z in zips]}"
    )

ARCHIVO_ZIP = zips[0]

CARPETA_ORIGEN = Path("parciales_extraidos")

if not CARPETA_ORIGEN.exists():

    print(f"Extrayendo {ARCHIVO_ZIP.name}...")

    with ZipFile(ARCHIVO_ZIP, "r") as zip_ref:
        zip_ref.extractall(CARPETA_ORIGEN)

    print("Extracción finalizada.")

CARPETA_P2 = Path("Parcial2")
CARPETA_EXAMENES = Path("Examenes")
CARPETA_DUDOSOS = Path("Dudosos")
CARPETA_OTROS = Path("Otros")

CARPETA_P2.mkdir(exist_ok=True)
CARPETA_EXAMENES.mkdir(exist_ok=True)
CARPETA_DUDOSOS.mkdir(exist_ok=True)
CARPETA_OTROS.mkdir(exist_ok=True)


def extraer_texto(pdf_path):
    texto = ""

    try:
        doc = fitz.open(pdf_path)

        paginas_a_leer = min(3, len(doc))

        for i in range(paginas_a_leer):
            texto += doc[i].get_text()

        doc.close()

    except Exception as e:
        print(f"Error leyendo {pdf_path.name}: {e}")

    return texto[:12000]


def detectar_examen(texto):
    texto_lower = texto.lower()

    indicadores = [
        "examen de:",
        "id examen",
        "id examen:",
        "acta:",
    ]

    for indicador in indicadores:
        if indicador in texto_lower:
            return True

    return False


def clasificar(nombre_archivo, texto):

    if detectar_examen(texto):
        return "EXAMEN"

    prompt = f"""
Eres docente universitario de Estructuras de Datos y Algoritmos 2.

Debes clasificar el siguiente documento en EXACTAMENTE una de estas categorías:

PARCIAL_1
PARCIAL_2
EXAMEN
DUDOSO
NO_ES_PARCIAL

Prioriza el contenido de los ejercicios por encima del nombre del archivo.

Temas típicos de PARCIAL 2:

- Programación Dinámica
- DP
- Greedy
- Algoritmos Avaros
- Backtracking
- Grafos
- Camino mínimo
- Floyd
- Dijkstra
- Coloreo de grafos
- Optimización
- Recurrencias
- Complejidad algorítmica
- Diseño de algoritmos

Temas típicos de PARCIAL 1:

- ABB
- AVL
- Heap
- Hash
- Tablas hash
- Listas
- Pilas
- Colas
- Árboles binarios
- Árboles balanceados
- TADs básicos

Indicadores de EXAMEN:

- Mención explícita a examen
- Id Examen
- Acta
- Encabezados de examen

Si no puedes determinar con confianza responde DUDOSO.

Nombre del archivo:
{nombre_archivo}

Contenido:
{texto}

Responde ÚNICAMENTE con una de las categorías.
"""

    try:
        respuesta = client.responses.create(
            model="gpt-5-mini",
            input=prompt
        )

        return respuesta.output_text.strip().upper()

    except Exception as e:
        print(f"Error clasificando {nombre_archivo}: {e}")
        return "DUDOSO"


pdfs = list(CARPETA_ORIGEN.rglob("*.pdf"))

print(f"Se encontraron {len(pdfs)} PDFs")

for indice, archivo in enumerate(pdfs, start=1):

    print(f"\n[{indice}/{len(pdfs)}] Analizando {archivo.name}")

    texto = extraer_texto(archivo)

    if len(texto.strip()) == 0:
        categoria = "DUDOSO"
    else:
        categoria = clasificar(
            archivo.name,
            texto
        )

    print(f" -> {categoria}")

    if categoria == "PARCIAL_2":

        shutil.copy2(
            archivo,
            CARPETA_P2 / archivo.name
        )

    elif categoria == "EXAMEN":

        shutil.copy2(
            archivo,
            CARPETA_EXAMENES / archivo.name
        )

    elif categoria == "DUDOSO":

        shutil.copy2(
            archivo,
            CARPETA_DUDOSOS / archivo.name
        )

    else:

        shutil.copy2(
            archivo,
            CARPETA_OTROS / archivo.name
        )

print("\nProceso finalizado.")
print(f"Parciales 2: {CARPETA_P2}")
print(f"Exámenes: {CARPETA_EXAMENES}")
print(f"Dudosos: {CARPETA_DUDOSOS}")
print(f"Otros: {CARPETA_OTROS}")