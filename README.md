# uzmorph-segtok

[![PyPI version](https://img.shields.io/pypi/v/uzmorph-segtok.svg)](https://pypi.org/project/uzmorph-segtok/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-green.svg)](https://www.python.org/)
[![License: MIT and GPL-3.0](https://img.shields.io/badge/License-MIT%20%2B%20GPL--3.0%20(lexicon)-blue.svg)](https://github.com/UlugbekSalaev/uzmorph-segtok/blob/main/LICENSE)

**uzmorph-segtok** (UzMorphSegTok) divides Uzbek words into morphemes and tokenizes Uzbek text so that subword tokens do not cross morpheme boundaries:

```text
kitoblarimizda          →  kitob + lar + imiz + da
Bolalar maktabga ketishdi  →  ▁Bola | lar | ▁maktab | ga | ▁ket | ish | di
```

It is the software of the paper *Ending-Constrained Neural Morphological Segmentation and Morphology-Aware Tokenization for Uzbek* (IEEE Access, submitted). The package contains:

- **FEMSeg-uz**, a neural segmenter whose output is restricted to the segmentations allowed by the complete set of endings (CSE) of Uzbek and a stem lexicon;
- **CSE-Seg+P**, a rule-based segmenter that chooses among the same allowed segmentations with corpus statistics;
- two **morphology-aware tokenizers** (BPE and Unigram, 32,000 tokens) trained on news text segmented by FEMSeg-uz.

The trained segmenter, the tokenizers and the resources they need are included in the package, so nothing is downloaded at run time.

This repository also contains the code, data splits, trained models and result files of the paper; see [Reproducing the paper](#reproducing-the-paper).

- PyPI: <https://pypi.org/project/uzmorph-segtok/>

## Installation

```bash
pip install uzmorph-segtok
```

Requirements: Python 3.8 or newer, PyTorch 1.12 or newer and Hugging Face `tokenizers` 0.19 or newer.

## Morphological segmentation

```python
from uzmorphsegtok import FEMSegmenter, CSESegmenter

fem = FEMSegmenter()                       # neural segmenter FEMSeg-uz

print(fem.segment("kitoblarimizda"))
# ['kitob', 'lar', 'imiz', 'da']

print(fem.segment("o'qituvchilarimizning", as_string=True))
# o'qituvchi + lar + imiz + ning

print(fem.segment("ishlayotganlarning", as_string=True))
# ishla + yotgan + lar + ning

rule = CSESegmenter()                      # rule-based segmenter CSE-Seg+P
print(rule.segment("yuragim", as_string=True))
# yurag + im
```

`segment(word)` returns the list of morphemes: the stem first, then the suffixes. With `as_string=True` the morphemes are joined with `" + "`. The morphemes are written as they appear in the word, so the stem of `yuragim` is `yurag` (the dictionary form is *yurak*).

Creating a segmenter takes about 5–20 seconds, because the CSE table and the lexicon of 51,597 stems are indexed first. Create it once and reuse it. Segmented words are cached, and `fem.prefetch(list_of_words)` segments many words in batches.

## Morphology-aware tokenization

```python
from uzmorphsegtok import load_morph_tokenizer

bpe = load_morph_tokenizer("bpe_fem_32000", use_segmenter=True)

text = "Bolalar maktabga ketishdi"
print(bpe.tokenize(text))
# ['▁Bola', 'lar', '▁maktab', 'ga', '▁ket', 'ish', 'di']

ids = bpe.ids(text)
print(ids)
# [4037, 234, 1151, 232, 693, 245, 243]

print(bpe.decode(ids))
# Bolalar maktabga ketishdi

print(bpe.encode("Kitoblarimizda"))        # (token id, start, end) in the original text
# [(8039, 0, 5), (234, 5, 8), (577, 8, 12), (231, 12, 14)]
```

The Unigram tokenizer is used the same way:

```python
uni = load_morph_tokenizer("uni_fem_32000", use_segmenter=True)
print(uni.tokenize("Bolalar maktabga ketishdi"))
# ['▁Bola', 'lar', '▁maktab', 'ga', '▁ket', 'ish', 'd', 'i']
```

| Name | Model | Vocabulary |
|---|---|---:|
| `bpe_fem_32000` | Byte Pair Encoding | 32,000 |
| `uni_fem_32000` | Unigram | 32,000 |

**Segmented and raw mode.** With `use_segmenter=True` (segmented mode) FEMSeg-uz first marks the morpheme boundaries of every word, and no token can cross them. This is the mode evaluated in the paper and the recommended one. With `use_segmenter=False` (raw mode) the text is tokenized as it is; this is faster but tokens may cross morpheme boundaries.

The underlying Hugging Face tokenizer is available as `bpe.tok` (a `tokenizers.Tokenizer`).

## How it works

1. **Allowed segmentations.** The 1,444 suffix chains of the CSE table of UzMorphAnalyser are divided into 124 morpheme types. Together with a stem lexicon (51,597 stems), they define for every word the set of allowed segmentations Ω(w): the word may be divided only into a lexicon stem (or an unknown stem) followed by a suffix chain of the table, with its allomorphs.
2. **CSE-Seg+P** chooses among the allowed segmentations with paradigm statistics counted on 1.4 million news sentences.
3. **FEMSeg-uz** is a character-level tagger (convolutions of widths 3, 5 and 7, a BiLSTM, a Transformer layer and a CRF; 299,804 parameters) that also reads a CSE channel showing where allowed boundaries are. With hard decoding it outputs only segmentations from Ω(w). It was trained on synthetic words, news words segmented by CSE-Seg+P and the words of the UzUDT training part.
4. **Tokenizers.** The news corpus segmented by FEMSeg-uz was used to train the BPE and Unigram models. A boundary character between morphemes is removed during pre-tokenization, so learned tokens never contain a morpheme boundary.

## Results reported in the paper

Morphological segmentation on the test part of the reference set derived from the UzUDT treebank (UD 2.18): 1,584 words, 1,257 morpheme boundaries. P, R, F1: precision, recall and F1 of the boundaries; CI: 95% bootstrap confidence interval of F1; EM: exact match of the whole segmentation (%).

| System | P | R | F1 | CI of F1 | EM |
|---|---:|---:|---:|:---:|---:|
| Morfessor | 63.76 | 66.35 | 65.03 | 62.56–67.52 | 59.60 |
| Morfessor + UD | 76.31 | 84.33 | 80.12 | 77.75–82.24 | 77.90 |
| UzMorphAnalyser | 83.89 | 96.10 | 89.58 | 87.98–91.09 | 85.29 |
| CSE-Seg | 84.37 | 94.91 | 89.33 | 87.75–90.89 | 85.73 |
| CSE-Seg+P | 90.88 | 95.15 | 92.97 | 91.77–94.12 | 90.72 |
| CSE-Seg+P+UD | 91.91 | 95.86 | 93.85 | 92.64–94.99 | 91.92 |
| **FEMSeg-uz** (hard decoding, mean of 3 seeds) | **92.40** | **97.06** | **94.67** | **93.59–95.69** | **92.91** |

UD: the gold words of the UzUDT training part are also used.

The FEMSeg-uz model in the package is the main model of the paper trained with seed 17. In five-fold cross-validation over all 684 sentences, FEMSeg-uz reaches a boundary F1 of 95.53%.

Agreement of token boundaries with the reference morpheme boundaries on the same test part (%). Missed: reference boundaries inside words that are not token boundaries; stem: words whose stem boundary is a token boundary.

| Tokenizer | Boundary F1 | Missed | Stem |
|---|---:|---:|---:|
| BPE trained on raw text | 74.3 | 73.5 | 24.0 |
| Unigram trained on raw text | 76.5 | 69.6 | 24.1 |
| **`bpe_fem_32000`, segmented mode** | **94.1** | **2.1** | **97.1** |
| **`uni_fem_32000`, segmented mode** | **86.8** | **1.4** | **98.1** |
| mT5 | 66.4 | 58.0 | 53.1 |
| XLM-R | 68.8 | 53.6 | 48.4 |
| mBERT | 62.8 | 52.5 | 47.5 |

News classification with a Transformer trained from scratch (nine categories, mean ± SD over three seeds):

| Tokenizer | Tokens per document | Macro-F1 (%) |
|---|---:|---:|
| BPE trained on raw text | 84 | 69.8 ± 0.5 |
| Unigram trained on raw text | 86 | 70.0 ± 0.2 |
| `bpe_fem_32000`, segmented mode | 119 | 71.7 ± 0.4 |
| `uni_fem_32000`, segmented mode | 128 | 72.0 ± 0.0 |
| mT5 | 155 | 71.6 ± 0.4 |
| XLM-R | 132 | 71.8 ± 0.6 |
| mBERT | 169 | 71.7 ± 0.3 |

The tokenizers that respect morpheme boundaries give higher macro-F1 than the raw-text tokenizers and produce shorter sequences than the multilingual tokenizers.

## Notes

- Words are segmented one by one, without context. Only suffixes in the CSE table are separated: the stem may itself contain derivational suffixes.
- The segmenters work on the Uzbek Latin alphabet. The letters o‘ and g‘ can be typed with any apostrophe sign.
- The reproduction scripts of the paper (data download with checksums, training, evaluation, figures) are described [below](#reproducing-the-paper).

## Repository layout

This repository holds the installable package and everything needed to repeat the experiments of the paper on a CPU.

| Folder | Content |
|---|---|
| `uzmorphsegtok/` | the Python package published on PyPI (segmenters, tokenizers and the files they need) |
| `uzseg/` | the research library used by the scripts: text normalization, the CSE table and its division into morphemes, the sets of allowed segmentations Ω(w), CSE-Seg and CSE-Seg+P, FEMSeg-uz, tokenizers, evaluation measures |
| `scripts/` | the experiment steps `s00` … `s10`, described below |
| `data/cse/uzmorphanalyser_0.0.22/` | the CSE table (`affixes.csv`) and three stem lists of UzMorphAnalyser 0.0.22 |
| `data/splits/` | the document ids of every part of the news dataset (tokenizer training and test corpus, classification training, development and test data) |
| `data/reference/` | the reference segmentation derived from UD_Uzbek-UzUDT r2.18 |
| `data/checksums.json` | SHA-256 checksums of all prepared data files |
| `models/femseg/` | 24 FEMSeg-uz models: 8 configurations × 3 seeds (17, 29, 43) |
| `models/tokenizers/` | 18 BPE and Unigram tokenizers (Hugging Face Tokenizers JSON files) |
| `models/*.bin` | Morfessor models |
| `results/` | all result files used in the paper (JSON) |
| `paper/figures.py` | draws the data figures of the paper from `results/` |

The modules of `uzmorphsegtok/` are those of `uzseg/` with paths inside the package, `segment()` methods, `load_morph_tokenizer()` and the decoder of `decode()`.

## Reproducing the paper

### External data (downloaded by step 0)

| Resource | Version | License | Use in the paper |
|---|---|---|---|
| UD_Uzbek-UzUDT | UD release 2.18, commit `170a1b3` | CC BY-SA 4.0 | reference set: official train part (483 sentences) for gold training words and development, official test part (201 sentences) for testing |
| Uzbek News Dataset (Kuriyozov et al., 2023) | v0.0.1, [doi:10.5281/zenodo.7677431](https://doi.org/10.5281/zenodo.7677431) | CC BY 4.0 | tokenizer corpus, paradigm statistics, corpus words of FEMSeg-uz, classification data |
| apertium-uzb stem lexicon | commit `1bdee4a` | GPL-3.0 | lexical support of candidate segmentations |

The news dataset is not redistributed: step 1 rebuilds every text file from the downloaded archive, and `scripts/verify_release.py` checks that the result is byte-identical to the data used in the paper.

### Installation

Python 3.12 and the packages in `requirements.txt` (CPU versions are enough):

```bash
git clone https://github.com/UlugbekSalaev/uzmorph-segtok.git
cd uzmorph-segtok
pip install -r requirements.txt
```

### Checking the released models (about 40 minutes)

```bash
python run_all.py 0 2                 # download, prepare and segment the data
python scripts/verify_release.py      # compare checksums and recompute the scores of the released models
```

The second command prints `same` or `DIFFERENT` for every prepared data file and for the scores of CSE-Seg, CSE-Seg+P, the main tokenizers and all 24 FEMSeg-uz models.

### Repeating all experiments

```bash
python run_all.py                     # steps 0-10
```

| Step | Script | What it does |
|---|---|---|
| 0 | `s00_download_data.py` | downloads UzUDT r2.18, the news dataset and the apertium-uzb lexicon, checks the checksums |
| 1 | `s01_prepare_data.py` | stem lexicon, morpheme division of the CSE table, reference set, filtered news documents, fixed splits, tokenizer corpus, classification data |
| 2 | `s02_segment_corpus.py` | paradigm statistics, selection of β and γ on the UzUDT train part, segmentation of the corpus by CSE-Seg+P |
| 3 | `s03_train_tokenizers.py` | BPE and Unigram tokenizers on the raw and the segmented corpus, V = 8K, 16K, 32K, 48K |
| 4 | `run_femseg_all.py` | FEMSeg-uz: 8 configurations × 3 seeds, and five-fold cross-validation of the main model |
| 5 | `s06_eval_segmenters.py` | Morfessor, Morfessor+UD, UzMorphAnalyser, CSE-Seg, CSE-Seg+P, CSE-Seg+P+UD |
| 6 | `s08_femseg_tokenizers.py` | tokenizers on the corpus segmented by FEMSeg-uz |
| 7 | `s05_eval_tokenizers.py`, `s09_examples.py` | tokenizer statistics on held-out text, agreement with morpheme boundaries, examples |
| 8 | `s07_extrinsic.py`, `check_models.py` | news classification (11 tokenizers × 3 seeds; BPE-raw and BPE-CSE+seg also with 5,000 training documents per category), check of the saved models |
| 9 | `s10_analysis.py` | bootstrap confidence intervals, McNemar tests, stem check, seen and unseen words, cross-validation |
| 10 | `paper/figures.py` | figures |

All random choices use fixed seeds (2026 for data splits; 17, 29 and 43 for the neural models). The full run takes about 35 hours on a laptop with a four-core Intel Core i5-1135G7 processor and 8 GB of memory, without a GPU.

### Building the package

```bash
pip install build
python -m build                       # writes dist/uzmorph_segtok-<version>.tar.gz and .whl
```

Only `uzmorphsegtok/` goes into the package; the research folders are left out (see `MANIFEST.in`).

## Data and licenses

The code and the trained models are under the MIT License (`LICENSE`). The data files keep the licenses of their sources (see `data/LICENSES.md` and `uzmorphsegtok/data/LICENSES.md`):

- `data/reference/`: CC BY-SA 4.0 (derived from UD_Uzbek-UzUDT);
- `data/splits/`: CC BY 4.0 (ids of the Uzbek News Dataset);
- `data/cse/uzmorphanalyser_0.0.22/` and `uzmorphsegtok/data/affixes.csv`: MIT (UzMorphAnalyser);
- `uzmorphsegtok/data/stems.csv`: the stem lexicon built in step 1 from apertium-uzb, **GPL-3.0** (`LICENSE-GPL-3.0.txt`); the scripts build their own copy, `data/cse/stems.csv`, from the downloaded source;
- `uzmorphsegtok/data/paradigm_stats.json`: CC BY 4.0 (statistics of the Uzbek News Dataset).

## Citation

If you use uzmorph-segtok, please cite the paper (the reference will be updated after publication):

> O. Yusupov, U. Salaev, R. Yusupov, Sh. Mamadjanov, and Sh. Kholikulov, "Ending-Constrained Neural Morphological Segmentation and Morphology-Aware Tokenization for Uzbek," *IEEE Access*, 2026, submitted.

```bibtex
@article{yusupov2026segtok,
  author  = {Yusupov, Ozod and Salaev, Ulugbek and Yusupov, Rabbim and Mamadjanov, Shukhrat and Kholikulov, Sherzod},
  title   = {Ending-Constrained Neural Morphological Segmentation and Morphology-Aware Tokenization for {Uzbek}},
  journal = {IEEE Access},
  year    = {2026},
  note    = {Submitted}
}
```

## Related packages

- [uzmorph-nn](https://pypi.org/project/uzmorph-nn/): word-level morphological analysis (BiGRU, BiLSTM, Transformer).
- [uzmorph-net](https://pypi.org/project/uzmorph-net/): sentence-level analysis with lemmas and UD features.
- [UzMorphAnalyser](https://pypi.org/project/UzMorphAnalyser/): rule-based analyser built on the complete set of endings.

## Changelog

**0.1.3** (2026-12-02)

- Shorter description on PyPI (installation, use, results and the paper). No change in the code or the models.

**0.1.2** (2026-12-02)

- `decode()` returns the original text again (`Bolalar maktabga ketishdi` instead of `▁Bola lar ▁maktab ...`).
- License information: the bundled lexicon `stems.csv` comes from apertium-uzb and is under GPL-3.0; the package metadata and `uzmorphsegtok/data/LICENSES.md` now say so, and the GPL text is included.
- New README with the results of the paper. The project moved to <https://github.com/UlugbekSalaev/uzmorph-segtok>.
- Requires `tokenizers` 0.19 or newer.

**0.1.1** (2026-11-24): README and metadata.

**0.1.0** (2026-11-24): first release.
