# release-tags-demo

A small demo of releasing with tags instead of release branches. Devs merge to `main`. QA creates an rc tag to test a commit in CT, then a release tag on the same commit to ship it. GitHub Actions builds the image, pushes it to a personal Docker Hub account and tells a free Render web service to run it.

```
PR -> main            CI: tests + image build (nothing pushed)
v1.5.0-rc.1           build, push image, deploy to CT   (Render service for ct)
v1.5.0                promote the rc image, deploy to prod (Render service for prod)
Run "Roll back prod" with v1.4.0 to go back
```

| Workflow | Trigger | What it does |
|---|---|---|
| `ci.yml` | PR, push to `main` | Three required checks: `lint` (Ruff, Hadolint), `test` (unit tests, image build) and `security` (Bandit, Trivy on source and image). Nothing is pushed |
| `rc.yml` | tag `v*.*.*-rc.*` | Checks the commit is on `main` and that `lint`, `test` and `security` passed on it, tests, builds and pushes `user/release-tags-demo:<tag>` (linux/amd64), deploys to CT |
| `release.yml` | tag `v*.*.*` (not rc) | Checks the commit is on `main` and has a matching rc tag, retags that rc image as the release (no rebuild), deploys to prod |
| `rollback.yml` | manual | Redeploys an earlier release tag to prod |
| `deploy.yml` | called by the three above | Calls the Render deploy hook with the image, then waits until the service reports the expected version. A promoted release is the rc build, so prod reports the rc tag (`v1.0.1-rc.1` for `v1.0.1`) |

The release workflow fails if the commit has no `<release>-rc.*` tag. That is what guarantees prod runs the image QA tested in CT.

## One-time setup

1. **Docker Hub.** Create a Read & Write access token. After the first push, make the `release-tags-demo` repository **public** (Render pulls it without credentials).
2. **Repository secrets** (Settings, Secrets and variables, Actions): `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`.
3. **Two Render web services**, one for CT and one for prod. In Render choose New, Web Service, Existing image, and enter `docker.io/<you>/release-tags-demo:latest` (any tag that exists; the first deploy replaces it). Pick the Free instance type. On each service:
   - Add the environment variable `APP_ENV` = `ct` or `prod`. The app reports it at `/`.
   - Set the health check path to `/healthz`.
   - Copy its **Deploy Hook** URL (Settings) and its public URL.
4. **GitHub environments** `ct` and `prod` (Settings, Environments), each with two environment secrets:
   - `RENDER_DEPLOY_HOOK_URL`: that service's deploy hook URL (it contains a key, so keep it secret).
   - `RENDER_SERVICE_URL` (a variable, not a secret): that service's public URL, for example `https://demo-ct.onrender.com`.
   On `prod` you can add yourself as a required reviewer so each release waits for approval.

Free Render services sleep after 15 minutes without traffic, so the first request after a quiet period is slow. The deploy job waits up to 10 minutes for the service to report the new version.

## Run it

```bash
# After a PR has merged to main:
git switch main && git pull
git tag v1.0.0-rc.1 && git push origin v1.0.0-rc.1     # deploys to CT
curl https://<ct-service>.onrender.com/                  # {"version": "v1.0.0-rc.1", "environment": "ct", ...}

git tag v1.0.0 && git push origin v1.0.0                 # promotes the same image to prod
curl https://<prod-service>.onrender.com/
```

Creating the tag in the GitHub releases page works too: pick or create the tag, choose the commit, label rc tags as pre-releases, and publish.

If QA rejects an rc, fix forward on `main` and create `v1.0.0-rc.2`. Never move or reuse a tag.

## Rollback

Actions, "Roll back prod", Run workflow, enter an earlier release tag such as `v1.0.0`. The workflow redeploys that image. The bad tag stays as the record of what was released.

## Rulesets and required checks

`.github/rulesets/` holds importable rulesets that require the three CI checks on `main` and protect `v*` tags. `docs/DEMO.md` has a step-by-step demo, including how to make each check fail on purpose.

## Run it locally

```bash
python -m unittest discover -s app -v
ruff check . && ruff format --check .
docker build -t release-tags-demo --build-arg VERSION=local .
docker run --rm -p 8000:8000 release-tags-demo
```
