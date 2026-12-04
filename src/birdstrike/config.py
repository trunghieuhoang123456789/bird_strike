"""Project-wide settings. Change values here, not inside the code."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# ---- Data sources (no account or token needed)
STRIKES_URL = ("https://raw.githubusercontent.com/rfordatascience/tidytuesday/"
               "master/data/2019/2019-07-23/wildlife_impacts.csv")
ELTON_URL = "https://raw.githubusercontent.com/RS-eco/traitdata/master/data/elton_birds.rda"

RAW_DIR = ROOT / "data" / "raw"
STRIKES_RAW = RAW_DIR / "wildlife_impacts.csv"
ELTON_RDA = RAW_DIR / "elton_birds.rda"
ELTON_CSV = RAW_DIR / "elton_birds.csv"
SPECIES_MAP = ROOT / "data" / "species_map.csv"        # hand-built: FAA name -> EltonTraits name
PROCESSED_DIR = ROOT / "data" / "processed"
STRIKES_CLEAN = PROCESSED_DIR / "strikes.parquet"
RESULTS_DIR = ROOT / "results"
FIG_DIR = ROOT / "paper" / "figures"
APP_DATA_DIR = ROOT / "app" / "data"

# ---- Unit conversions
KT_TO_MS = 0.514444        # 1 knot = 0.514444 m/s
FT_TO_M = 0.3048           # 1 foot = 0.3048 m
LB_TO_KG = 0.453592        # 1 pound = 0.453592 kg

# ---- Certification (14 CFR 25.571(e) airframe: 4 lb bird; 25.631 tail: 8 lb bird; both at VC, sea level)
VC_KT = 340                        # ASSUMPTION: design cruise speed of a narrow-body jet (B737 / A320 class)
VC_GRID = [300, 320, 340, 360]     # sensitivity check
CERT_BIRDS_LB = {"4-lb bird (airframe, 25.571)": 4, "8-lb bird (tail, 25.631)": 8}

# ---- Damage codes: N none, M minor, M? uncertain level, S substantial
DAMAGE_ANY = {"N": 0, "M": 1, "M?": 1, "S": 1}         # main choice: M? counts as damaged
DAMAGE_ANY_STRICT = {"N": 0, "M": 1, "M?": 0, "S": 1}  # sensitivity: M? counts as not damaged

# ---- Phase of flight: main phases kept for the "where is the risk" tables
MAIN_PHASES = ["Take-Off Run", "Climb", "En Route", "Descent", "Approach", "Landing Roll"]
HEIGHT_BANDS_FT = [-1, 0, 100, 500, 1000, 3000, 100_000]
HEIGHT_LABELS = ["0 (ground)", "1-100", "101-500", "501-1,000", "1,001-3,000", "above 3,000"]
ENERGY_BANDS_KJ = [0, 0.1, 1, 5, 15]   # the cert energies are added on top in certification.energy_bands

# ---- Group names ("Gulls", "Hawks") -> pattern of species names that belong to the group.
# Used ONLY in the sensitivity check: the group gets the median mass of its identified strikes.
GROUP_PATTERNS = {
    "Gulls": r"\bgull$", "Sparrows": r"sparrow$", "Blackbirds": r"blackbird$", "Hawks": r"hawk$",
    "Swallows": r"swallow$|martin$", "Doves": r"dove$", "Pigeons, doves": r"dove$|pigeon$",
    "Ducks": r"mallard|teal$|pintail|wigeon|scaup|gadwall|shoveler|duck$|bufflehead|canvasback",
    "Geese": r"goose$|\bbrant$", "Ducks, geese, swans": r"mallard|teal$|pintail|duck$|goose$|swan$",
    "Egrets": r"egret$", "Herons": r"heron$", "Owls": r"owl$", "New World vultures": r"vulture$",
    "Meadowlarks": r"meadowlark$", "Grackles": r"grackle$", "Crows": r"crow$", "Terns": r"tern$",
    "Plovers": r"plover$|killdeer", "Swifts": r"swift$", "Wrens": r"wren$", "Thrushes": r"robin$|thrush$",
}

# ---- Large birds of Vietnam (scientific names, matched in EltonTraits)
VIETNAM_BIRDS = {
    "Painted stork (cò lạo Ấn Độ)": "Mycteria leucocephala",
    "Grey heron (diệc xám)": "Ardea cinerea",
    "Asian openbill (cò nhạn)": "Anastomus oscitans",
    "Black-crowned night-heron (vạc)": "Nycticorax nycticorax",
    "Black kite (diều hâu)": "Milvus migrans",
    "Cattle egret (cò ruồi)": "Bubulcus ibis",
}
VIETNAM_SPEEDS_KT = {"approach (140 kt)": 140, "climb below 10,000 ft (250 kt)": 250}
