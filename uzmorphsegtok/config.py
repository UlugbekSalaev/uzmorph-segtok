"""Package-internal configuration for uzmorph-segtok runtime paths."""
import os

PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PACKAGE_DIR, "data")
MODELS_DIR = os.path.join(PACKAGE_DIR, "models")

# Data resources
CSE_CSV = os.path.join(DATA_DIR, "affixes.csv")
LEXICON = os.path.join(DATA_DIR, "stems.csv")
CORPUS_DIR = DATA_DIR  # contains paradigm_stats.json

# Model resources
SEG_DIR = os.path.join(MODELS_DIR, "femseg")
TOK_DIR = os.path.join(MODELS_DIR, "tokenizers")
