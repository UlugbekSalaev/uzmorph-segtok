# UzMorphSegTok (uzmorph-segtok)

[![PyPI version](https://img.shields.io/pypi/v/uzmorph-segtok.svg)](https://pypi.org/project/uzmorph-segtok/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.8+](https://img.shields.io/badge/python-3.8+-green.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-1.12+-red.svg)](https://pytorch.org/)

**UzMorphSegTok** (`uzmorph-segtok`) is an open-source Python library for **neural morphological segmentation** and **morphology-aware subword tokenization** for the Uzbek language.

Agglutinative languages like Uzbek feature rich affixation chains (e.g., *kitob+lar+imiz+da*), which frequently cause conventional statistical tokenizers (such as standard BPE or WordPiece) to split across morpheme boundaries arbitrarily. This package provides:
1. **Morpheme Segmentation:** Neural (`FEMSeg-uz`) and rule-based (`CSE-Seg+P`) segmenters constrained by Uzbek morphotactics (Complete Set of Endings — CSE).
2. **Morphology-Aware Subword Tokenization:** Pretrained BPE and Unigram tokenizers that strictly preserve morpheme boundaries, preventing subword fragmentation in downstream LLM and NLP pipelines.

---

## Installation

Install via PyPI:

```bash
pip install uzmorph-segtok
```

Or install from source:

```bash
git clone https://github.com/UlugbekSalaev/UzMorphSegTok.git
cd UzMorphSegTok
pip install -r requirements.txt
```

---

## Quick Start

### 1. Morphological Segmentation (Morpheme Boundary Detection)

Extract constituent morphemes (root stem + inflectional suffix chains) from Uzbek words:

```python
from uzmorphsegtok import FEMSegmenter, CSESegmenter

# Neural segmenter: FEMSeg-uz (pretrained weights included, ~1.2 MB)
fem = FEMSegmenter()

print(fem.segment("kitoblarimizda"))
# Output: ['kitob', 'lar', 'imiz', 'da']

print(fem.segment("o'qituvchilarimizning", as_string=True))
# Output: "o'qituvchi + lar + imiz + ning"

print(fem.segment("maktabgacha", as_string=True))
# Output: "maktab + gacha"

# Rule-based segmenter: CSE-Seg+P (fast lexicon & paradigm matching)
rule = CSESegmenter()
print(rule.segment("yuragim", as_string=True))
# Output: "yurag + im"
```

---

### 2. Morphology-Aware Subword Tokenization

The library provides pretrained tokenizers (32,000 vocabulary size) trained on segmented news corpora.

#### Version A: BPE Morphology-Aware Tokenizer (`bpe_fem_32000`)

```python
from uzmorphsegtok import load_morph_tokenizer

# Load BPE tokenizer with FEM morpheme boundary constraint
bpe = load_morph_tokenizer("bpe_fem_32000", use_segmenter=True)

text = "Bolalar maktabga ketishdi"

tokens = bpe.tokenize(text)
ids = bpe.ids(text)

print("BPE Tokens:", tokens)
# Output: ['▁Bola', 'lar', '▁maktab', 'ga', '▁ket', 'ish', 'di']

print("BPE IDs:   ", ids)
# Output: [4037, 234, 1151, 232, 693, 245, 243]

print("Decoded:   ", bpe.decode(ids))
# Output: "Bolalar maktabga ketishdi"
```

#### Version B: Unigram Morphology-Aware Tokenizer (`uni_fem_32000`)

```python
from uzmorphsegtok import load_morph_tokenizer

# Load Unigram subword tokenizer
uni = load_morph_tokenizer("uni_fem_32000", use_segmenter=False)

text = "Bolalar maktabga ketishdi"

tokens = uni.tokenize(text)
ids = uni.ids(text)

print("Unigram Tokens:", tokens)
# Output: ['▁Bola', 'lar', '▁maktab', 'ga', '▁ket', 'ish', 'd', 'i']

print("Unigram IDs:   ", ids)
# Output: [1749, 2, 295, 5, 127, 7, 22, 1]

print("Decoded:       ", uni.decode(ids))
# Output: "Bolalar maktabga ketishdi"
```

---

## Evaluation Benchmark

Evaluated on the official manually annotated `UzUDT` (Universal Dependencies Uzbek Treebank r2.18) benchmark:

| System | Boundary F1 (%) | 95% Confidence Interval | Exact Match (%) |
| :--- | :---: | :---: | :---: |
| Morfessor (Baseline) | 65.03 | 62.56 – 67.52 | 59.60 |
| Morfessor + UD | 80.12 | 77.75 – 82.24 | 77.90 |
| UzMorphAnalyser 0.0.22 | 89.58 | 87.98 – 91.09 | 85.29 |
| CSE-Seg | 89.33 | 87.75 – 90.89 | 85.73 |
| CSE-Seg+P | 92.97 | 91.77 – 94.12 | 90.72 |
| **FEMSeg-uz (Ours)** | **94.67** | **93.59 – 95.69** | **92.91** |

---

## Citation

If you use this library or models in your research, please cite our paper:

```bibtex
@article{yusupov2026uzmorphsegtok,
  author    = {Yusupov, Ozod and Salaev, Ulugbek and Yusupov, Rabbim and Mamadjanov, Shukhrat and Kholikulov, Sherzod},
  title     = {Ending-Constrained Neural Morphological Segmentation and Morphology-Aware Tokenization for Uzbek},
  journal   = {IEEE Access},
  year      = {2026},
  note      = {Submitted / Under Review}
}
```

---

## License

This software and its pretrained models are licensed under the [MIT License](LICENSE).
