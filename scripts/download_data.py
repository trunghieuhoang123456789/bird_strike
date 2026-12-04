"""Download the two raw files (about 9 MB). No account or token needed.
Also converts EltonTraits from R format (.rda) to CSV, so the rest of the project only needs pandas."""
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from birdstrike import config  # noqa: E402


def get(url, path):
    if path.exists():
        print(f"Already have {path.name}")
        return
    print(f"Downloading {url} ...")
    urllib.request.urlretrieve(url, path)
    print(f"Saved to {path}")


if __name__ == "__main__":
    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    get(config.STRIKES_URL, config.STRIKES_RAW)
    get(config.ELTON_URL, config.ELTON_RDA)
    if not config.ELTON_CSV.exists():
        import pyreadr
        pyreadr.read_r(str(config.ELTON_RDA))["elton_birds"].to_csv(config.ELTON_CSV, index=False)
        print(f"Converted to {config.ELTON_CSV}")
