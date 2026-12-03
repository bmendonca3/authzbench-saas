# Host Review Walkthrough

These are the commands a host reviewer runs to validate the public review package.

1. Clone the repository:
   ```bash
   git clone https://github.com/bmendonca3/authzbench-saas.git
   cd authzbench-saas
   ```

2. Check that you are on the commit you mean to review:
   ```bash
   git log -1
   ```

3. Install the package:
   ```bash
   pip install -e .
   ```

4. Run the public validation:
   ```bash
   python3 scripts/validate_public.py --include-scripted-baseline
   ```

5. Run the host-presentation validation. It checks host-facing links, templates, and schemas:
   ```bash
   python3 scripts/validate_host_presentation.py
   ```

6. Inspect the dry-run bundle in `platform/kaggle/dry-run-bundle/`. It shows the expected shape of a participant submission zip.

7. Build the host review bundle, a public-safe zip that holds only the allowed reviewer documents:
   ```bash
   python3 scripts/build_host_review_bundle.py --check
   ```
