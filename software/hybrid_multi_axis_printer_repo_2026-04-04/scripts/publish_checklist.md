# Publish Checklist

Before publishing this folder as a GitHub repository:

1. Replace placeholder URLs in:
   - `CITATION.cff`
   - `pyproject.toml`
   - `README.md` if you add badges
2. Verify the license choice is what you want.
3. Remove or keep large generated artifacts intentionally.
4. Initialize Git locally if needed.
5. Create the remote GitHub repository.
6. Push the contents.

Suggested first commands:

```powershell
cd C:\Users\ahmme\.vscode\hybrid_multi_axis_printer
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/USER_OR_ORG/hybrid-multi-axis-printer.git
git push -u origin main
```
