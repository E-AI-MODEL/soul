# Publication

- Live: https://soul.eaimodel.nl/
- Existing Cloudflare Pages project: `soul` (Direct Upload, production branch `main`).
- Fallback host: https://soul-5al.pages.dev/
- Dashboard: https://dash.cloudflare.com/c9d2470dc9f4606c0e706862a64b5a91/pages/view/soul
- The original successful production deployment is 8c9455fa-7c1a-4353-89f7-382a9a9ff789.

**Workflow:** GitHub Actions on PRs and pushes runs the secret-free build and validator. Manual Publish SOUL job on main builds that same output, and defaults to preview. Preview links are public. Review the exact deployment URL, not a mutable branch alias. Production requires the prior preview deployment ID; the script checks its project, environment, success and manifest digest, and ensures the current branch is still main. Record the approved dist digest and preserve an earlier successful production deployment for rollback.

The token belongs only in the GitHub `soul-publish` environment secret `CLOUDFLARE_API_TOKEN`; it should have only Cloudflare Pages Edit for the existing account. Cloudflare scopes Pages permissions at account level, not a single Pages project. The workflow hardwires the target and is limited to main. Do not copy tokens to code, logs or AI prompts. This project needs no DNS, Workers, KV, account administration or unrelated scopes.

Manual alternative: build and validate, zip the contents of `dist/` (index.html at root), choose Create deployment in the existing dashboard, and upload Preview first. Upload the same zip to Production after review; never upload the agent kit. Pages limits are 25 MiB per asset and 1,000 files for dashboard drag-and-drop. Do not convert or recreate the project.

References:
- https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/
- https://developers.cloudflare.com/pages/configuration/api/
- https://developers.cloudflare.com/pages/get-started/direct-upload/
- https://developers.cloudflare.com/pages/configuration/rollbacks/
