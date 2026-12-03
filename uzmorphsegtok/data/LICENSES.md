# Licenses of the bundled data files

The code and the trained models of uzmorph-segtok are under the MIT License. The data files in this folder keep the terms of their sources:

| File | Source | License |
|---|---|---|
| `affixes.csv` | complete set of endings (CSE) table of UzMorphAnalyser 0.0.22 (Salaev, 2024), <https://github.com/UlugbekSalaev/UzMorphAnalyser> | MIT |
| `stems.csv` | one-word entries of the Apertium lexicon for Uzbek, apertium-uzb commit 1bdee4a (<https://github.com/apertium/apertium-uzb>), and 19 stems of UzMorphAnalyser | GPL-3.0 (text: `LICENSE-GPL-3.0.txt` in the distribution) |
| `paradigm_stats.json` | paradigm statistics of CSE-Seg+P counted on the Uzbek News Dataset v0.0.1 (Kuriyozov et al., 2023), doi:10.5281/zenodo.7677431 | CC BY 4.0 |

`stems.csv` may be copied, changed and redistributed only under the GNU General Public License, version 3.

The models in `../models` were trained on the Uzbek News Dataset v0.0.1 (CC BY 4.0) and on words of UD_Uzbek-UzUDT, Universal Dependencies release 2.18 (CC BY-SA 4.0).
