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

- Source code, data splits and result files of the paper: <https://github.com/UlugbekSalaev/uzmorph-segtok>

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

## Data and licenses

The code and the trained models are under the MIT License. The bundled data files keep the licenses of their sources (see `uzmorphsegtok/data/LICENSES.md`):

- `affixes.csv`: CSE table of UzMorphAnalyser 0.0.22, MIT;
- `stems.csv`: stem lexicon built from the Apertium lexicon for Uzbek (apertium-uzb, commit 1bdee4a), **GPL-3.0** (the license text is included in the distribution);
- `paradigm_stats.json`: statistics counted on the Uzbek News Dataset v0.0.1 (doi:10.5281/zenodo.7677431), CC BY 4.0.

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
