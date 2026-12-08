# Swift Tax Rules

Tax and contribution rules for payroll, written as data and as expressions in SFL, the Swift
Formula Language, so a rule can be read, reviewed and tested without reading a program. Built for the
[Swift Payroll Engine](https://github.com/Dawdaborje/swift_payroll_engine) (it runs them; Odoo keeps the same kind of rule as XML
inside modules, ERPNext as spreadsheet-like tables).

## A rule pack

Two files side by side:

* `paye_2025.sfl` — one expression that gives the amount for **one pay period**. Numbers are exact
  decimals (never binary floating point). `bracket(x, [[upper, rate], ...])` is progressive tax by bands.
* `paye_2025.json` — what it is: country, kind, validity dates, **source** (the law it follows),
  **verified** (true only once someone has checked every figure against that source), the names it reads,
  its tables, and **tests** with the expected results.

### Options: more than one way to work a rule out

Some authorities publish both the rates and a printed table that rounds them (Gambia's PAYE table goes in D5
rows of monthly pay). A pack can offer both, in `options`; each choice replaces some of the pack's `constants`,
so the expression and the code reading it know no country:

```json
"options": { "method": { "label": "How the tax is worked out", "default": "formula", "choices": {
  "formula": { "label": "Formula: the bands applied to the exact pay", "constants": { "table_step": 0 } },
  "table":   { "label": "GRA's printed monthly tax table", "constants": { "table_step": 5 },
               "source_ref": "gm/gra_income_tax_table_2025.pdf" } } } }
```

Whoever uses the pack picks one choice per option; an option not picked takes its `default`. A choice may only
set constants the pack already has. A test runs with the choices in its own `options` (`{"method": "table"}`),
the defaults otherwise. See `countries/gm/paye_2025_r2.json`.

A published pack is never changed: Aether keeps the first copy of an id it sees, so a corrected pack gets a new
id (`ke.paye.2025` → `ke.paye.2025_r2`).

See `countries/example/` for a complete pack and `schemas/tax_rule.schema.json` for the format.

## Package for Aether or another consumer

Run `just package` to create `build/tax_rule_packs.zip`. The archive preserves the directory layout
under `countries/` and includes each complete rule pack's `.json` definition and matching `.sfl`
expression. Incomplete stubs are skipped. To choose another output path, run
`just package path/to/tax_rule_packs.zip`.

## Sources and what a test proves

* `source` in each pack cites the law or notice. `source_files` lists the saved copy of it under
  [`sources/`](sources), each with its SHA-256 and the URL and date it was read in
  [`sources/MANIFEST.json`](sources/MANIFEST.json). Pages change; the saved copy is what the pack was checked
  against. `python3 scripts/verify_sources.py` checks the hashes and that every verified pack has its sources.
* Each test says where its expected value comes from, in `origin`: `authority` (a figure or worked example the
  tax authority prints, with `source_ref` saying where), `secondary` (a third party's example) or `calculated`
  (worked out by hand from the source's rates). A `calculated` test shows the expression applies the cited
  figures correctly; it does not show the source gives that result. Packs not yet reviewed have no `origin`.

## Checking

```bash
cd ../swift_payroll_engine
cargo run -p swift_payroll_engine -- check-rules ../swift_statutory_rules/countries
```

Every pack loads, its expression is parsed, and its tests run; a pack with no tests fails. A pack that is
not `verified` is reported as such: do not pay anyone with one.

**Not yet:** `check-rules` still looks for `.cel` files, so it loads none since the rename to `.sfl`, and it does
not apply `options` (it would run a test meant for another choice with the default constants). Until the engine
catches up, Aether's `hr_payroll` checks every shipped pack, each test under its own choices:
`cargo test` in `plugins/borjestech/hrms/hr_payroll` after packaging into its `assets/rule_packs.zip`.

## Countries

Packs checked against an official source (see each pack's `source`): Kenya (ke: PAYE, NSSF, SHIF, housing
levy), Ghana (gh: PAYE 2026), Nigeria (ng: PAYE, pension), Uganda (ug: PAYE 2026), The Gambia (gm: PAYE) and
Senegal (sn: income tax, TRIMF, employer contribution).

Packs written but **unverified**; see [TO_CONFIRM.md](TO_CONFIRM.md) before using any of them: Ghana SSNIT,
Gambia SSHFC, Senegal IPRES and CSS (written from a secondary source), Bangladesh (bd), Egypt (eg), Hong Kong (hk), Indonesia (id), India (in), Morocco (ma),
Malaysia (my), Nigeria NHF, Pakistan (pk), Turkey (tr), Uganda NSSF.

`example/` holds demonstration packs with illustrative figures, including `gm.paye.demo` and
`gm.social.demo` (Gambian shape, invented numbers). Not law.

**Adding a country needs the official schedule** (the revenue authority's notice or the Finance Act
section) so that `source` can cite it and the tests are worked from it. Figures from memory do not belong
here.

## Licence

Copyright (c) 2026 Börje's Tech. The rule packs, schemas, scripts and packages in this repository are free
software under the **GNU Affero General Public License v3.0 or later** (`AGPL-3.0-or-later`); see `LICENSE`.
If you change them and distribute them, or let people use your modified version over a network, you must
publish your changes under the same licence.

The documents in `sources/` are saved copies of material from other publishers (tax authorities, gazettes and
some secondary commentary). They are kept as evidence for the figures in the packs, are **not** covered by this
licence, and stay under their publishers' own terms.

The rules are **not legal or tax advice**, and most are unverified: see `TO_CONFIRM.md` before using any of them.
