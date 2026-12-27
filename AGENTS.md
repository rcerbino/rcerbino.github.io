# Instructions for coding agents

1. **Read `CLAUDE.md` first**, in full, before changing anything. It holds the
   rules for this site: where things live, the writing style, what may be
   published and what must not be moved.

2. **Never push to `main`**: every push to `main` publishes the site at
   https://rcerbino.github.io. Work on a branch and open a pull request.
   - Exceptions: step 1 of the monthly update in `CLAUDE.md` (publications and
     their news items) may commit straight to `main`. The monthly Google Scholar
     snapshot may also commit its citation data straight to `main`.
   - The talks task is not an exception: it needs a branch, a pull request and
     Roberto's explicit approval before merging. Follow `CLAUDE.md` exactly.

3. **Build the site** from the root of the repository:

   ```
   python3 ddm/build.py                              # only after a change in ddm/: rewrites static/ddm/
   ~/.venvs/website/bin/python build.py --check      # writes the site to _site/, fails on problems
   python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
   ```

   Then open http://localhost:8000/. On Roberto's Mac, `~/.venvs/website` holds
   the two packages `build.py` needs (`pyyaml` and `jinja2`); elsewhere use any
   Python that has them. Ask before installing anything.

Do not edit `_site/` (generated, not committed) or the pages in `static/ddm/`
(generated, committed): change their sources and rebuild.

## Review routine

For any change to the DDM pages (`ddm/`, `static/ddm/`):

1. Make the change, rebuild (see above) and run the tests (listed in `CLAUDE.md`
   under "DDM pages"). For `test-text.js`, Playwright and its browser are in
   `~/.venvs/website-tests` on Roberto's Mac (not in the global npm folder):

   ```
   python3 ddm/build.py --preview && PLAYWRIGHT_BROWSERS_PATH=~/.venvs/website-tests/browsers NODE_PATH=~/.venvs/website-tests/node_modules node ddm/test-text.js
   ```

2. Start a Codex helper with T3 Code's `delegate_task`, in this same folder
   (`isolation: "shared"`), so that it sees changes not yet committed. Give it
   the full task: it cannot see the conversation. Ask it to report the folder
   and the `git diff` it sees. It only reviews: no edits, commits or pushes,
   and it does not start this routine itself. If `delegate_task` or Codex is not
   available, stop and tell Roberto; do not use another Claude instead.
3. Check each finding yourself. Fix what is right, and say why you reject the
   rest. After a fix, rebuild and test again. At most two review rounds.
4. At any step, stop and ask Roberto about any doubt on the physics, and before
   changing the physics engine or the analysis.
5. Commit, push the branch and open a pull request. Never merge it.
6. End with a short summary: what changed, what Codex found, what was rejected,
   what Roberto must decide, and the preview link.
