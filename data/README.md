# Data provenance, licences and acquisition

| Resource | Source / identifier | Licence | Status |
|---|---|---|---|
| CCMT maize images (raw, not augmented) | Mensah et al. (2023), Data in Brief, doi:10.1016/j.dib.2023.109306. Dataset: Mendeley Data, doi:10.17632/bwh3zbpkpv.1 | CC BY 4.0 (shown on the Mendeley record) | Record, licence and class list read on the record page. File download and counts: run `src/check_access.py inventory`. |
| FAO (2021) general IPM guidelines for fall armyworm | doi:10.4060/cb7549en | CC BY-NC-SA 3.0 IGO (printed in the document) | Academic, non-commercial use. Do not redistribute the PDF; store passage IDs and links. |
| FAO Fall Armyworm Early Action Policy Guide (Guidance Note 5) | openknowledge.fao.org (see `src/check_access.py`) | CC BY-NC-SA 3.0 IGO (printed in the document) | Same conditions. |
| FAO (2018) Farmer Field School guide; Prasanna et al. (2018) IPM guide | FAO Open Knowledge; CIMMYT/USAID | **Not yet confirmed** | Excluded from the corpus until the licence is confirmed from the imprint page. |
| Test questions | Written and labelled by the team | Team-owned | Labelled as team-written, not farmer feedback. |

## Known limits
- CCMT maize has 7 classes (fall armyworm, grasshopper, healthy, leaf beetle, leaf blight, leaf spot, streak virus) per the dataset record. Per-class counts for the *raw* images must be read from the downloaded folders.
- Use raw images only; the augmented set is derived from raw images and risks leakage between splits.
- Image results are within-source only; they say little about phone photos taken by farmers.
- No MoFA or CSIR document has been confirmed as public and licensed.

## Ethics
Public, licensed data only. No personal data, no human participants, no interviews.
