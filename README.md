# release-tags-demo

A small demo of releasing with tags instead of release branches. Devs merge to `main`. QA creates an rc tag to test a commit in QA, then a release tag on the same commit to ship it. GitHub Actions builds the image, pushes it to a personal Docker Hub account and runs it in a container.

```
PR -> main            CI: tests + image build (nothing pushed)
v1.5.0-rc.1           build, push image, deploy to QA     (container demo-qa, port 8081)
v1.5.0                promote the rc image, deploy to prod (container demo-production, port 8082)
Run "Roll back production" with v1.4.0 to go back
```

| Workflow | Trigger | What it does |
|---|---|---|
| `ci.yml` | PR, push to `main` | Unit tests and a Docker build, no push |
| `rc.yml` | tag `v*.*.*-rc.*` | Checks the commit is on `main`, tests, builds and pushes `user/release-tags-demo:<tag>`, deploys to QA |
| `release.yml` | tag `v*.*.*` (not rc) | Checks the commit is on `main` and has a matching rc tag, retags that rc image as the release (no rebuild), deploys to production |
| `rollback.yml` | manual | Redeploys an earlier release tag to production |
| `deploy.yml` | called by the three above | Runs the container on the self-hosted runner |

The release workflow fails if the commit has no `<release>-rc.*` tag. That is what guarantees production runs the image QA tested.

## One-time setup

1. **Docker Hub token.** In Docker Hub, go to Account settings, Personal access tokens, and create a token with Read & Write.
2. **Repository settings** (Settings, Secrets and variables, Actions):
   - Variable `DOCKERHUB_USERNAME`: your Docker Hub username.
   - Secret `DOCKERHUB_TOKEN`: the token from step 1.
3. **Environments.** Create `qa` and `production` (Settings, Environments). On `production` you can add yourself as a required reviewer so each release waits for approval.
4. **Self-hosted runner** on the machine with Docker (Settings, Actions, Runners, New self-hosted runner). Give it the label `demo` when you run `config.sh` (`--labels demo`). The runner's user must be able to run `docker` and `curl`. The repo is private, which is what makes a self-hosted runner safe to use here. Do not use one on a public repo.

The containers listen on `127.0.0.1` only, so nothing is exposed to the network.

## Run it

```bash
# After a PR has merged to main:
git switch main && git pull
git tag v1.0.0-rc.1 && git push origin v1.0.0-rc.1     # deploys to QA
curl localhost:8081/                                     # {"version": "v1.0.0-rc.1", "environment": "qa", ...}

git tag v1.0.0 && git push origin v1.0.0                 # promotes the same image to prod
curl localhost:8082/
```

Creating the tag in the GitHub releases page works too: pick or create the tag, choose the commit, label rc tags as pre-releases, and publish.

If QA rejects an rc, fix forward on `main` and create `v1.0.0-rc.2`. Never move or reuse a tag.

## Rollback

Actions, "Roll back production", Run workflow, enter an earlier release tag such as `v1.0.0`. The workflow redeploys that image. The bad tag stays as the record of what was released.

## Run it locally

```bash
python -m unittest discover -s app -v
docker build -t release-tags-demo --build-arg VERSION=local .
docker run --rm -p 8000:8000 release-tags-demo
```
