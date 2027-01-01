# SOUL

[**Explore SOUL →**](https://soul.eaimodel.nl/) · [Release workflow](../../actions/workflows/publish.yml)

![SOUL — the four friends](source/public/assets/allfour.webp)

A Dutch picture-book world in which children discover Stoffel, Otis, Uliya and Lio. The live foundation has an illustrated world map, four friends and an interactive picture book. The cinematic 3D world and characters are the next artistic milestone, not a feature already delivered.

## Start here

```sh
python3 scripts/build.py
python3 scripts/validate.py
python3 -m http.server 8000 --directory dist
```

Open http://localhost:8000. Python 3.11+ and Node.js are sufficient for the present static build.

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | Creative, technical and release contract |
| `SUPERPROMPT.md` | Full independent rebuild brief |
| `source/` | Page generator and approved public assets |
| `scripts/` | Build, validation and release tools |
| `docs/` | Design decisions, validation, publication |

No raw character reference sheets or unpublished manuscript files are tracked here. Keep the private authoring reference kit off this public repository and out of the web distribution. Public assets retain their existing rights; the repository does not grant a new licence to the artwork.

## Release

Use [Actions → Publish SOUL](../../actions/workflows/publish.yml) to build, validate and deploy a preview. For production, use the same validated distribution and the preview digest/deployment ID. The existing [Cloudflare dashboard](https://dash.cloudflare.com/c9d2470dc9f4606c0e706862a64b5a91/pages/view/soul) remains available for direct uploads and rollback. See [publication](docs/publication.md).

All deployment targets are isolated to the existing `soul` Pages project. No unrelated EAI sites, tools or DNS records are changed.
