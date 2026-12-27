# Install

Install only with `cluster-admin`, and only in `openshift-cnv`.

Current Red Hat docs for 4.22 split this into two applies: subscribe first, then create `HyperConverged` after the catalog is available. This repo follows that order. `startingCSV` is left unset so `stable` selects the build that matches the cluster. Pin it only when you need one exact version.

## 1. Subscribe

```bash
oc apply -k manifests/operator
oc get csv -n openshift-cnv
```

Wait until `PHASE` is `Succeeded` and `DISPLAY` is `OpenShift Virtualization`:

```text
NAME                                       DISPLAY                    VERSION   PHASE
kubevirt-hyperconverged-operator.v4.22.x   OpenShift Virtualization   4.22.x    Succeeded
```

If the CSV stays `Pending` or `InstallReady`, inspect the install plan:

```bash
oc get subscription hco-operatorhub -n openshift-cnv -o yaml
oc get installplan -n openshift-cnv
oc describe csv -n openshift-cnv
```

## 2. Deploy HyperConverged

Skip this if the operator already created the CR.

```bash
oc get hyperconverged -n openshift-cnv
oc apply -f manifests/operator/hyperconverged.yaml
```

On 4.21 and earlier, edit `manifests/operator/hyperconverged.yaml` and set `apiVersion: hco.kubevirt.io/v1beta1` before applying.

Watch conditions. `Available` and `ReconcileComplete` should be `True`. `Progressing` and `Degraded` should be `False`.

```bash
oc get hyperconverged kubevirt-hyperconverged -n openshift-cnv \
  -o jsonpath='{range .status.conditions[*]}{.type}={.status}{"\n"}{end}'
```

Some 4.22 docs still query the converted object through `hyperconvergeds.v1beta1.hco.kubevirt.io`. Either name works when both versions are served:

```bash
oc get hyperconvergeds.hco.kubevirt.io -n openshift-cnv
```

## 3. Confirm workloads can schedule

```bash
oc get nodes
oc get kubevirt -n openshift-cnv
oc get pods -n openshift-cnv
virtctl version
```

`virt-handler` should be running on every node that is allowed to run guests. Nodes tainted or labeled out of the virt workload will show `virt-handler` missing there.

## Uninstall notes

Deleting the Subscription does not delete guest disks. Delete lab VMs and PVCs first (`oc delete -k manifests/lab`), then the operator, and only then consider leftover PVCs in `openshift-cnv`.
