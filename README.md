# arxiv-harvest

Finds arXiv papers with **experimental** nonlinear-crystal data (material constants and device-level results), reads them
with the SubQ API, and keeps only rows whose number is backed by a verbatim quote from the paper.
Extracted data is committed **encrypted** to the `harvest-data` branch of this repo (folder `vault/`, one `.enc` file per data file;
see `harvest/vault.py`). The AES key is derived in the workflow from the secret `DATA_REPO_TOKEN` (keep that secret; do not change it).
A copy of the key, encrypted for the owner's RSA key (`harvest/vault_public.pem`), is `vault/key.rsa`.
Final tables: `harvest/final/arxiv_lab.csv`, `harvest/final/arxiv_material.csv`; tests: `harvest/tests/<name>/`.

## Setup (repo Settings -> Secrets and variables -> Actions)
- `SUBQ_KEY_1`, `SUBQ_KEY_2`, ... : SubQ API keys. All live keys are used; a key that fails on credit/quota/auth is dropped and the next one takes over.
- `DATA_REPO_TOKEN` : any value; used only as the encryption seed. Do not change or delete it, or older data cannot be opened by the workflow.
- The workflow writes the data branch with its own `GITHUB_TOKEN`.
- optional variable `DATA_BRANCH` (default `harvest-data`).
- optional: earlier verified rows in `harvest/prior/` of the data branch (`verified_lab.csv`, `verified_material.csv`, `done_ids.txt`) are merged and skipped.

## Run
Actions -> harvest -> Run workflow.
- Test: `test = t20`, `ids = <20 ids>` (or `limit = 20`). Results in `harvest/tests/t20/` of the data branch.
- Full: stage `all`. It searches (arXiv API + OpenAlex), screens abstracts with SubQ, extracts the kept papers, merges.
  Each run stops after ~5.5 h, saves, and starts the next run itself until the queue is empty.

## Sources and limits
- PDFs: public bucket `gs://arxiv-dataset` over anonymous HTTPS (free, no requester-pays, no rate rule).
- LaTeX source and the search API: arxiv.org, one request every 3.1 s from ONE runner (the workflow allows one run at a time).
- SubQ Savant allows 10 concurrent requests per organization; the client uses 9 per key.

## Checks on every row (harvest/verify.py)
quote found in the PDF text or LaTeX source; value is a number in the quote; marked measured; known quantity; physical range.
Rows read from a page image (garbled table, no LaTeX) are kept only when the value is also on that page's text, and flagged.

## Get the data
```
git fetch origin harvest-data && git worktree add ../data harvest-data
python -m harvest.vault unpack ../data/vault ../plain --private-key arxiv-harvest-PRIVATE-KEY.pem
```
