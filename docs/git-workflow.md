# Git pull and push

Remote: `https://github.com/DeokarT/openshift-virt-practice.git`

Use a branch per exercise so `main` stays applyable.

## Clone

```bash
git clone https://github.com/DeokarT/openshift-virt-practice.git
cd openshift-virt-practice
git status
git pull
```

## Change, commit, push

```bash
git checkout -b exercise/instancetype-note
# edit a file, for example docs/exercises.md
git add docs/exercises.md
git commit -m "Note the memory value that practice.small applied."
git push -u origin exercise/instancetype-note
```

Open a pull request when you want review:

```bash
gh pr create --fill
```

## Update local main

```bash
git checkout main
git pull origin main
```

If `git pull` reports diverging branches, look at `git status` before rebasing or merging. Do not force-push `main`.

## Checks before you push

```bash
python3 -m pip install pyyaml
python3 scripts/validate_yaml.py
```

GitHub Actions runs the same check on every push and pull request.
