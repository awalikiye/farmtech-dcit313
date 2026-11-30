# AI use and verification log

| Date | Tool | Used for | Verification | Verified by |
|---|---|---|---|---|
| 2026-11-29 | Claude (Anthropic), chat | Drafted the Milestone 2 proposal text from the team's M1 pitch and the handbook; searched for candidate sources and datasets; drafted the architecture figure and `src/check_access.py`. | See below. | [ ] team member initials |

## What was checked against the source pages
- CCMT: Mendeley Data record (CC BY 4.0, Ghana farms, 24,881 raw images, maize classes) and Data in Brief record.
- Papers: Mohanty et al. (2016), Geifman & El-Yaniv (2017), Lewis et al. (2020), Singh et al. (2024) abstracts/records; Koffi et al. (2021) and Tambo et al. (2023) abstracts and records for the figures quoted.
- FAO 2021 guidelines and Guidance Note 5: licence statement seen in the document text.
- MoFA (2022): extension-ratio values as printed in the programme-based budget table.

## Still to verify by the team (do not skip)
- [ ] Read each cited paper beyond the abstract and confirm the sentence we attribute to it.
- [ ] Confirm the licence of the FAO 2018 FFS guide and the Prasanna et al. (2018) guide from their imprint pages.
- [ ] Confirm that PlantVillage's maize subset has no pest classes (statement in the "Changes since M1" row).
- [ ] Run `python src/check_access.py urls` and `inventory`, and keep `data/access_log.md`.
- [ ] Confirm the date/year of the FAO Guidance Note 5 and complete its reference.
