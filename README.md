# OpenShift Virtualization practice

Practice repo for OpenShift Virtualization (KubeVirt on OpenShift): install the operator, create a halted lab VM, then work through storage, networking, and live migration.

The lab manifests target a cluster that already has OpenShift Virtualization installed. Operator install is a separate, cluster-admin step.

## Layout

| Path | What it is |
| --- | --- |
| `manifests/lab/` | Safe to apply. Namespace, instance type, halted Fedora VM, SSH Service. |
| `manifests/operator/` | Cluster-admin install: namespace `openshift-cnv`, OperatorGroup, Subscription. |
| `manifests/examples/` | Extra objects. Read them before applying. |
| `docs/` | How the pieces fit together, plus exercises. |
| `scripts/validate_yaml.py` | Parses every YAML file. Manifests must have `apiVersion` and `kind`. |

## Prerequisites

- `git`
- `oc` logged in to a cluster
- `virtctl` (from the OpenShift console, or the `virtctl` kubectl plugin)
- For the operator manifests: `cluster-admin`
- Python 3 and PyYAML, only if you want to validate locally

## Validate

```bash
python3 -m pip install pyyaml
python3 scripts/validate_yaml.py
```

## Lab VM

This does not start the guest. `runStrategy` is `Halted`, and the disk is a `containerDisk`, so nothing is imported until you start the VM.

```bash
oc apply -k manifests/lab
oc get vm,vmi,instancetype,preference -n openshift-virt-lab
virtctl start fedora-practice -n openshift-virt-lab
virtctl console fedora-practice -n openshift-virt-lab
```

Cloud-init creates user `fedora` with password `ChangeMe-lab-only` and expires it at first login. That password is for an isolated lab only.

Stop the guest and confirm the VM object remains:

```bash
virtctl stop fedora-practice -n openshift-virt-lab
oc get vm,vmi -n openshift-virt-lab
```

## Install the operator

Only on a cluster where you are allowed to install operators. Details are in [docs/install.md](docs/install.md).

```bash
oc apply -k manifests/operator
oc get csv -n openshift-cnv -w
oc apply -f manifests/operator/hyperconverged.yaml
oc get hyperconverged -n openshift-cnv
```

The operator must live in `openshift-cnv`. Other namespaces fail.

## Exercises

Work through [docs/exercises.md](docs/exercises.md). Use [docs/git-workflow.md](docs/git-workflow.md) when you want to practice `clone`, `pull`, and `push`.

## Remove the lab

```bash
oc delete -k manifests/lab
```
