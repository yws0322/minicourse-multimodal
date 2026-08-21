# Minicourse: Multimodal Learning for Disease Classification & Survival Prediction

Multimodal learning is now standard in computational pathology and radiology papers, but most
tutorials stop at a single fixed architecture, which leaves learners without a feel for the design
choices that matter. This minicourse works through one complete multimodal pipeline on real data,
with every step readable and runnable: H&E whole-slide images (WSI) + multiparametric MRI (mpMRI) +
structured clinical records, predicting prostate cancer biochemical recurrence (BCR) on the
[CHIMERA challenge](https://chimera.grand-challenge.org/) Task 1 cohort (95 patients, labeled for
recurrence after prostatectomy).

The same two labels (`BCR`, `time_to_follow-up/BCR`) drive **two downstream tasks**: binary
**classification** of the BCR event, and censoring-aware **survival analysis** of time to event.
Three fusion strategies (early / intermediate / late) are trained and compared side by side for
both tasks.

- **Course site:** <https://yws0322.github.io/minicourse-multimodal/> — the written course, with
  worked explanations, figures, and a Colab link per section.
- **PDF:** [`minicourse-multimodal.pdf`](minicourse-multimodal.pdf) — the whole site as one
  printable document, regenerated with
  `uv run --with weasyprint python tools/build_pdf.py`.
- **Notebooks:** [`notebooks/`](notebooks/) — the runnable course. Start at `00`.
- **Credits, sources, and AI use:** see [below](#acknowledgements) and the site's
  [Credits page](https://yws0322.github.io/minicourse-multimodal/09-credits/).

## Course roadmap

| # | Notebook | Site section | Content |
|---|----------|--------------|---------|
| 00 | `00_environment_setup.ipynb` | — | Install `uv`, sync the environment, register the Jupyter kernel |
| 01 | `01_data_preparation.ipynb` | 02 Data Preparation | Download data, WSI tissue detection + patching, clinical encoding, labels and CV splits |
| 02 | `02_feature_extraction.ipynb` | 03 Model Architecture | H-optimus-0 (WSI) and MRI-PTPCa (mpMRI) embeddings, final block only |
| 03 | `03_fusion_models.ipynb` | 03 Model Architecture | ABMIL pooling, prediction head, and the three fusion architectures |
| 04 | `04_train.ipynb` | 04 Training Protocols | Slide-level training rows, discrete-time NLL survival loss, cross-validation |
| 05 | `05_inference_evaluation.ipynb` | 05–06 Inference, Evaluation | Inference, slide-to-patient aggregation, metrics, KM curves, attention heatmaps |

Sections 01 (Background), 07 (Conclusion), 08 (Quiz), and 09 (Credits & AI Use) on the site have
no accompanying notebook.

## Repository layout

```
minicourse-multimodal/
├── notebooks/               # the course itself — run these in order, starting at 00
├── src/                     # model code shared verbatim across notebooks (see "Conventions")
│   ├── mri_ptpca.py         #   adapted third-party MRI encoder (CNN + ViT)
│   └── fusion_models.py     #   ABMIL, prediction head, losses, the three fusion models
├── docs/                    # the GitHub Pages course site (plain HTML/CSS, no build step)
├── tools/build_pdf.py       # renders docs/ into minicourse-multimodal.pdf
├── data/                    # created by the notebooks; gitignored
│   ├── raw/task1/           #   CHIMERA data (downloaded, or symlinked from an existing copy)
│   ├── prepared/            #   clinical feature vectors, WSI patch manifests
│   ├── labels/              #   train/test label CSVs with CV folds
│   └── features/            #   WSI/MRI embeddings (notebook 02 onward)
├── pyproject.toml           # uv-managed environment + dependencies
├── uv.lock                  # pinned versions
└── minicourse-multimodal.pdf
```

## Setup

The project is managed with [uv](https://docs.astral.sh/uv/).
`notebooks/00_environment_setup.ipynb` is the full walkthrough; the short version:

```bash
git clone https://github.com/yws0322/minicourse-multimodal.git
cd minicourse-multimodal

uv sync                                   # resolve + install into .venv/
uv run python -m ipykernel install --user \
  --name minicourse-multimodal --display-name "minicourse-multimodal"
```

Two things worth knowing before running notebook 02:

- **No system libraries needed.** WSI reading uses the pure-Python `openslide-bin` wheel, which
  bundles a prebuilt OpenSlide C library. Convenient on clusters where you cannot `apt` or `brew`
  install anything yourself.
- **H-optimus-0 is gated.** Request access on
  [Hugging Face](https://huggingface.co/bioptimus/H-optimus-0), then put your token in a local
  `.env` file (`HF_TOKEN=...`; see `.env.example`). Notebooks load it with `python-dotenv`, so no
  interactive login is required.

### Getting the data

CHIMERA Task 1 is on a public S3 bucket, so no credentials or challenge registration are needed:

```bash
aws s3 sync --no-sign-request s3://chimera-challenge/v2/task1/ data/raw/task1/
```

If you already have a copy (e.g. on shared storage), symlink it in instead —
nothing downstream depends on how the files got there:

```bash
mkdir -p data/raw && ln -s /path/to/existing/chimera/task1 data/raw/task1
```

Notebook 01, Step 1 covers both routes, including how to pull a small patient subset for a first
pass. Whole-slide images are gigapixel files, so a full run wants real storage and a GPU: Colab
works for reading the notebooks, but not for an end-to-end pass.

## Conventions

**Everything that is part of the tutorial lives in the notebooks** — downloads, preprocessing,
patch extraction, label prep, training loops, evaluation — as explained, executable cells. Reuse
between notebooks happens through files on disk (patch manifests, embeddings, label CSVs), not
through imported pipeline helpers.

`src/` holds two exceptions:

- `mri_ptpca.py` — a large third-party model architecture that would hurt the notebook if pasted
  into it. Notebook 02 still writes the MRI *preprocessing* inline, since that is the part worth
  reading.
- `fusion_models.py` — code that notebook 03 develops and explains inline, cell by cell, and that
  notebook 04 then needs verbatim in order to run. Importing it beats redefining ~150 identical
  lines.

## Acknowledgements

### Dataset

- [**CHIMERA challenge**](https://chimera.grand-challenge.org/), Task 1 (prostate cancer
  biochemical recurrence prediction), hosted on Grand Challenge. ~95 patients, each with H&E
  whole-slide images, an mpMRI exam, and a structured clinical record. No patient data is
  redistributed in this repository, and use of the data is subject to the organizers' terms.

### Reference implementations

- [**HIMF-Surv**](https://github.com/bowang-lab/HIMF-Surv) (Bo Wang Lab, Apache-2.0) — "Hierarchical
  Intra- and Inter-Modality Fusion for Multimodal Survival Prediction in Prostate Cancer", the
  course author's own prior work and the implementation this course is built from. It follows the
  same pipeline on the same CHIMERA Task 1 dataset; `src/mri_ptpca.py` is adapted from its MRI
  feature extractor, and `PredictionHead` matches its MLP head.
- [**nnMIL**](https://arxiv.org/abs/2511.14907) — source of the multi-slide convention used here:
  each slide is an independent training row, and predictions are aggregated to the patient level
  after inference, on probabilities and risk scores rather than raw logits.
- [**MRI-PTPCa**](https://github.com/StandWisdom/MRI-based-Predicted-Transformer-for-Prostate-cancer)
  — the CNN + ViT prostate MRI architecture used as the radiology encoder.
- [**H-optimus-0**](https://huggingface.co/bioptimus/H-optimus-0) (Bioptimus) — the pathology
  foundation model used as the WSI patch encoder, loaded through `timm`.

This course is a teaching rebuild rather than a copy. Deliberate differences from HIMF-Surv
(each explained where it appears in the course): only the
final transformer block's embedding is used instead of layer-wise aggregation; H-optimus-0 replaces
UNI as the WSI encoder; the MRI encoder's third input channel is the real high-b-value series
rather than a zero-filled placeholder; three fusion strategies are compared instead of one fixed
hierarchical architecture; and all of a patient's slides are used rather than only the first.

### Software

[uv](https://docs.astral.sh/uv/), [PyTorch](https://pytorch.org/),
[timm](https://github.com/huggingface/pytorch-image-models),
[vit-pytorch](https://github.com/lucidrains/vit-pytorch),
[OpenSlide](https://openslide.org/) (via `openslide-bin`), [SimpleITK](https://simpleitk.org/),
[lifelines](https://lifelines.readthedocs.io/), [scikit-learn](https://scikit-learn.org/), NumPy,
pandas, and Matplotlib. Exact versions are pinned in `uv.lock`.
[CLAM](https://github.com/mahmoodlab/CLAM), [TRIDENT](https://github.com/mahmoodlab/TRIDENT), and
[TIAToolbox](https://github.com/TissueImageAnalytics/tiatoolbox) are recommended in the course as
alternatives to the hand-rolled WSI pipeline, but are not used by this code.

### Figures

Data figures were generated by this course's notebooks from CHIMERA data, and the schematic
diagrams were prepared for this course. Two figures are reproduced from published papers and are
cited in place on the site: Kline et al., *npj Digital Medicine* 5, 171 (2022),
[doi:10.1038/s41746-022-00712-8](https://doi.org/10.1038/s41746-022-00712-8), and "The 2021 WHO
Classification for Gliomas and Implications on Imaging Diagnosis: Part 1", *J. Magn. Reson.
Imaging* 58(3), 677–689 (2023),
[doi:10.1002/jmri.28743](https://doi.org/10.1002/jmri.28743) (CC BY-NC-ND 4.0).

## Use of AI

**Course content was written by the author.** The explanations, the pipeline design, the notebook
code, the figures, and the quiz are the author's own work.

**AI assistance was used in two specific ways**, both with
[Claude Code](https://claude.com/claude-code) (Anthropic):

1. **Website design and front-end implementation** — the layout, styling, navigation, and HTML
   under `docs/`, and the script that renders the site to PDF.
2. **Sentence-level language polishing** — text drafted by the author was revised for grammar,
   wording, and consistent terminology.

AI was not used to choose the course's subject matter or structure, to select the models and
fusion strategies, or to produce results. Every number and figure comes from the notebooks in this
repository, which the author wrote and ran.
