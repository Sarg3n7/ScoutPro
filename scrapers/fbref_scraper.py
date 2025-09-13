import argparse
import re
import time
import os
import pandas as pd
import requests
from src.utils.py import get_logger, load_yaml

logger = get_logger("fbref_scraper", "logs/fbref_scraper.log")

def fetch_url(url, headers):
    logger.info(f"Fetching {url}")
    r = requests.get(url, headers=headers, timeout=15)
    r.raise_for_status()
    return r.text

def extract_tables_from_html(html):
    # FBref sometimes comments tables inside <!-- ... -->
    cleaned = re.sub("<!--|-->", "", html)
    tables = pd.read_html(cleaned)
    return tables

def scrape_players(url, out_csv, config):
    headers = {"User-Agent": config.get("user_agent")}
    html = fetch_url(url, headers)
    tables = extract_tables_from_html(html)
    # find a plausible players table: heuristics
    players_df = None
    for t in tables:
        cols = [str(c).lower() for c in t.columns.astype(str)]
        if "player" in " ".join(cols):
            players_df = t
            break
    if players_df is None:
        logger.error("Could not find players table on the page")
        raise SystemExit(1)
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    players_df.to_csv(out_csv, index=False)
    logger.info(f"Wrote {len(players_df)} rows to {out_csv}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", type=str, help="FBref page url", required=True)
    ap.add_argument("--out", type=str, default="data/raw/players_fbref.csv")
    ap.add_argument("--config", type=str, default="config/scraper_config.yaml")
    args = ap.parse_args()
    cfg = load_yaml(args.config)
    scrape_players(args.url, args.out, cfg)
    time.sleep(cfg.get("rate_limit_seconds", 2))
