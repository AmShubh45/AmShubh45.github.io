# Gita Sarathi retrieval check

Use Python 3.10+ from this folder. No API key or third-party package is needed.

    git clone https://github.com/AmShubh45/parth-gita-assistant.git parth-source
    git -C parth-source checkout 4c4d304610fd14dd1b5581ef52f4b69335e36766
    python3 run.py ./parth-source

The script overwrites results.json. Compare its input hashes and ranks against the version in Git. It imports the retriever only. Run it only with a trusted checkout.

Each of 12 authored situations has three parallel prompts. The proposed reference lists use verified translations and draw on the draft situation map. They are incomplete and overlap with the system being evaluated. This is a development check, not independent validation. Do not tune on it and call it a test set.

BM25 uses the original English tokenization and corpus but turns off situation detection, which disables both keyword expansion and ranking bonuses. Combined uses Retriever.search on raw text. Neither receives a model-generated English paraphrase or topic IDs. The application normally requests eight candidates and may add model context.

Hit@k counts prompts with any designated verse in the first k candidates. MRR@5 averages the reciprocal rank of the first match, scoring misses as zero. Empty means no candidates. Ranks in results.json start at one. All scores describe retrieval only.
