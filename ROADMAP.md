# Local AI roadmap

Local AI is a single-user, local-first app. Each person installs it from
GitHub and chooses which folders to index on their machine. The CLI and
Spotlight-style Mac launcher share one index, settings, and Python query logic.

## 1. Installable CLI

The first GitHub release should support this workflow from a fresh install.

- [ ] Package the existing scripts behind the `local-ai` command.
- [ ] Run `local-ai doctor` to check Ollama and the required chat and embedding models.
- [ ] Run `local-ai add ~/Documents` to index a chosen folder.
- [ ] Run `local-ai ask "How do I run this project?"` to query indexed project files.

## 2. Incremental indexing

- [ ] Detect added, changed, moved, and deleted files. Remove stale results and reuse unchanged work.
- [ ] Support folder exclusions and remove previously indexed content when a folder is excluded.
- [ ] Show indexed folders and their last update times with `local-ai status`.

## 3. Spotlight-style Mac launcher

- [ ] Open the launcher with a global shortcut and show matching files as the user types.
- [ ] Press Return to open the selected file.
- [ ] Use a separate shortcut to ask a question and display an answer with clickable sources.
- [ ] Keep the index loaded in a small background process that runs the shared Python backend.

## 4. Hybrid search and local caching

- [ ] Combine keyword and semantic search for exact filenames, code symbols, and natural-language queries.
- [ ] Cache embeddings by content hash and embedding model so unchanged content can reuse its vectors.
- [ ] Enable semantic answer caching only after verifying that source changes, deletions, and exclusions invalidate affected answers.

## Access across both interfaces

Before displaying file contents or reusing a cached answer, verify that
each source is still in scope and readable by the current user.

## Deferred

Multi-tenant RAG is outside the personal-install scope. Revisit cost-aware
routing when users can choose between faster and more capable local models.
