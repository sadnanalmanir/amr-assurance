# Sources

Survey date: 2026-08-14. The shipped pack does **not** contain ISO 3691-4
text. Zone names and the idea of extra warnings in hazard zones come from
public secondary descriptions. Speed and confidence numbers are pack
choices.

## Official instrument

1. ISO. *ISO 3691-4:2023, Industrial trucks — Safety requirements and
   verification — Part 4: Driverless industrial trucks and their systems.*
   Replaces ISO 3691-4:2020 (withdrawn 2023-06-12).
   https://www.iso.org/standard/83545.html

## Public secondary descriptions used for zone vocabulary

2. GT Engineering. Notes on ISO 3691-4 operating zone, operating hazard
   zone, and clearance (0.5 m × 2.1 m). Used only as a public description
   of zone *kinds*, not as official text.
   https://www.gt-engineering.it/en/insights/machinery-safety/norma-iso-3691-4-2020-gt-engineering/

3. Pilz. *Updated edition of ISO 3691-4 published* (2023-09-28). Restricted
   zones and conditions for higher speed; person detection, modes, braking
   as the operational subjects of the standard.
   https://www.pilz.com/en-US/company/news/articles/238928

4. ANSI blog. *ISO 3691-4:2023 — Driverless Industrial Trucks* (2023-07-10).
   Public paraphrase of braking (stop within the personnel-detection range)
   and overspeed stop.
   https://blog.ansi.org/ansi/iso-3691-4-2023-driverless-industrial-trucks/

## Adjacent, not encoded

5. Regulation (EU) 2023/1230 (Machinery). Legal classification of a
   machinery safety component is a placing-on-the-market question, handled
   by the sister project `legal-determinations`, not by this pack.

6. ISO 34503 / ASAM OpenODD / UL 4600. ODD and design-time safety cases
   for on-road ADS. Out of scope for this warehouse-AMR pack.

## Product pattern

7. `legal-determinations` — regulation pack + system profile → replayable
   determination. This project uses the same artifact shape at mission
   time: constraint pack + mission profile → assurance proof.
