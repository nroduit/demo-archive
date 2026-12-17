# Sources and terms of the samples

Each folder of this repository is listed with where its files come from and under which terms they can be used.
The review was made on 2026-12-17 from the headers of the files and the pages of the sources.

As far as the headers tell, the patient names and identifiers in the files are made up or replaced.

**Terms**

- **CC0**: made for this repository, in the public domain ([text](LICENSES/CC0-1.0.txt)).
- **Written**: the source gives a license or a permission, described in the table.
- **Public, no written terms**: the source publishes the files as test data, but no license was found. They are here for the same use, testing. Ask the source before you redistribute them.
- **Unknown**: the source or its terms are not known.

If you own one of these files, or know where it comes from, please [open an issue](https://github.com/nroduit/demo-archive/issues). A file is removed on request of its owner.

## Made for this repository

| Folder | Content | Terms |
|---|---|---|
| `demo/audio`, `demo/video` | synthetic melody and test films, made by `tools/make_samples.py` | CC0 |
| `demo/ecg` | synthetic 12-lead ECG, made by the waveform generator of Weasis | CC0 |
| `demo/pdf` | page of text and print of the synthetic ECG | CC0 |
| `demo/ko`, files `2.25.*` only | key objects, measurements and labels written by Weasis 5 | CC0 |
| manifests (`*.xml`), `tools`, documentation | | CC0 |

## Written terms

| Folder | Source | Terms |
|---|---|---|
| `Lumbar`, `demo/ko` (MR images) | OsiriX DICOM sample library, lumbar MR | Redistributed here with the permission of OsiriX. The permission is not passed on: ask [OsiriX](https://www.osirix-viewer.com/) before you redistribute them |
| `demo/rt` | Test data of [dicompyler](https://github.com/bastula/dicompyler), a breast plan with its CT, structures and dose | The plan, the structures, the dose and one CT image are published in [dicompyler-core](https://github.com/dicompyler/dicompyler-core) under the [BSD 3-Clause license](LICENSES/BSD-3-Clause-dicompyler.txt). The other CT images are from the same study; no separate terms were found for them |

## Public, no written terms

| Folder | Source |
|---|---|
| `demo/mlut`, `demo/vlut`, `demo/clut`, `demo/pr-area`, `demo/pr-clut`, `demo/pr-commplex`, `demo/pr-graphics`, `demo/pr-mlut`, `demo/pr-overlay`, `demo/pr-plut`, `demo/pr-shutter`, `demo/pr-spatial`, `demo/pr-text`, `demo/pr-vlut`; `demo/overlay` (files `1.2.276.*`) | Synthetic images and presentation states of OFFIS and David Clunie, from the [display consistency test environment](https://dcmtk.org/download/mesa_cpi/) made for IHE. The [article](https://offis.de/en/offis/publication/dicom-image-display-consistency-a-test-environment.html) about it calls the suite open source, without naming a license |
| `demo/sr` | Structured reporting samples of OFFIS, with images of DICOM demonstrations, by their headers |
| `demo/compression1` | Compressed sample images of DICOM Working Group 4, published by NEMA. Their [description](https://groups.google.com/g/comp.protocols.dicom/c/jMgS-1VZUVg) by David Clunie names the original sources: GE, Toshiba, Philips, Fuji and others |
| `demo/compression2`, `demo/compression3`, `demo/international`, `demo/pixel-depth-signed`, `demo/pixel-depth-unsigned`, `demo/pixel-padding`, `demo/pixel-spacing` | Test files whose identifiers are in the range of David Clunie (PixelMed), from the public DICOM datasets of NEMA; the individual files were not traced |
| `demo/float` | Floating point sample converted with the PixelMed tools, by its headers |
| `demo/seg` | Head MR and its segmentation, example of [fs2dicom](https://github.com/corticometrics/fs2dicom) by CorticoMetrics, published for the [DICOM4QI](https://dicom4qi.readthedocs.io/en/latest/results/seg/freesurfer/) demonstration of RSNA 2018. The software is under a BSD license; no terms were found for the images |
| `demo/shutter` (CR) | Synthetic images of IHE, by their headers |
| `3d/head-neck` | CT of the head and neck, from the public data server of Kitware |

## Unknown

| Folder | What is known |
|---|---|
| `demo/overlay` (files `1.3.12.*`) | Three head MR of a Siemens TrioTim, 2009 |
| `demo/shutter` (RF) | Siemens fluoroscopy, 2006, de-identified with the tools of David Clunie |
| `demo/pr-ge` | CT of a GE LightSpeed with presentation states of a GE workstation, 2001; a test by its name |
| `demo/color`, `us-palette.dcm` | Ultrasound images of several manufacturers, gathered to test the color models; `us-palette.dcm` is a copy of one of them |
| `demo/pixel-nonsquare` | MR of a Bruker research scanner, 2013, and an ultrasound image |

## Changes made to the files

- Patient names and identifiers, study and series descriptions: replaced by the name of the test in most of the `demo` folders.
- `3d/head-neck`: fields that kept the values before de-identification removed.
- `demo/seg` and the head MR of `demo/overlay`: private Siemens headers removed.
- `demo/overlay` and `demo/pr-overlay`: birth date replaced by 1989-01-01.
