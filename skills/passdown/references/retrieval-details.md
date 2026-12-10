# Passdown Retrieval Internals & Overrides

Read this reference only when troubleshooting retrieval misses, truncation, semantic indexing, or overriding retriever/index paths.

## Focused Search & Scoring

- `auto` combines keyword matches with up to three local semantic candidates.
- Keyword matches score parsed user/assistant turns (not tool calls, tool outputs, or raw JSONL fields), ranking by query terms and frequency within permitted scope. Common terms cannot dominate a multi-term query alone.
- Multiple distinctive terms normally need one turn; adjacent user-to-assistant turns can match when each contributes a different rare term. Because this narrow rule can still miss wording spread across turns or join unrelated adjacent statements, read both turns.
- A recognized four-line automation wrapper is excluded from candidate scoring and embeddings, while its full instruction remains in handoff turns so task restrictions stay visible. Its task name and ID stay in `automation_contexts`; an ID-only match may represent a run without a result. If `instruction_status` is `truncated` or `omitted`, read the original session to recover full task restrictions.
- Optional local `jieba` segments Chinese queries; if unavailable, a literal fallback runs and is reported in `keyword_status.tokenizer`.

## Semantic Candidates & Truncation

- Inspect `semantic_status.matches` even when keyword results exist; read the original session to verify plausible candidates.
- Returned `ordinal` and character `offset` locate the matched passage inside the parsed source turn; with `--session` or `--file`, inspect the source directly if truncation is reported.
- When `semantic_passage_truncated` is true, the token budget was too small for the whole matched passage — check the original before concluding.
- Semantic-only candidates never enter a keyword-matched handoff automatically; with no keyword hits, extracted semantic candidates remain unverified.
- The local model and private disposable session index store no transcript text. Semantic scores are **not** proof of relevance: inspect source turns and reject unrelated candidates.
- `semantic_status` reports fresh vs. in-scope sessions and sampled long sessions; incomplete coverage means a miss cannot prove absence. Indexing advances incrementally, re-indexes changed sessions, and falls back on missing model/errors.

## Environment Overrides & Legacy Retrievers

- `PASSDOWN_EMBEDDING_MODEL_PATH`: override default local `multilingual-e5-small` path.
- `PASSDOWN_SEMANTIC_STATE_DIR`: relocate private semantic index.
- `PASSDOWN_DISABLE_SEMANTIC=1`: restore legacy automatic retriever.
- `--retriever keyword`: keyword-only search.
- `--retriever zvec`: legacy character-feature index (not the semantic model).
