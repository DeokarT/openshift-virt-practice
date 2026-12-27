# Exercises

Do these on a cluster where OpenShift Virtualization is already `Available`. Check your work with the command under each item. Suggested branch names are in [git-workflow.md](git-workflow.md).

## 1. Operator health

```bash
oc get csv -n openshift-cnv
oc get hyperconverged kubevirt-hyperconverged -n openshift-cnv \
  -o jsonpath='{range .status.conditions[*]}{.type}={.status}{"\n"}{end}'
oc get pods -n openshift-cnv --no-headers | grep -v Running || true
```

Done when the CSV phase is `Succeeded`, `Available` is `True`, and no operand pod is stuck.

## 2. Apply the lab without starting a guest

```bash
oc apply -k manifests/lab
oc get vm fedora-practice -n openshift-virt-lab -o jsonpath='{.spec.runStrategy}{"\n"}'
oc get vmi -n openshift-virt-lab
```

Done when the run strategy is `Halted` and there is no VMI.

## 3. Boot and shut down

```bash
virtctl start fedora-practice -n openshift-virt-lab
oc get vmi fedora-practice -n openshift-virt-lab
virtctl console fedora-practice -n openshift-virt-lab
virtctl stop fedora-practice -n openshift-virt-lab
oc get vm,vmi -n openshift-virt-lab
```

Done when you reached a login prompt, then stop left the VM in place and removed the VMI.

## 4. Instance type is authoritative

Edit a **copy** of the VM and add `spec.template.spec.domain.resources.requests.memory: 1Gi` while `practice.small` is still referenced.

```bash
oc apply -f your-copy.yaml
```

Done when admission rejects the VM. Put the memory change into `manifests/lab/instancetype.yaml` instead, re-apply, and start again.

## 5. Service endpoints

With the VM running:

```bash
oc get endpoints fedora-practice -n openshift-virt-lab
oc get vmi fedora-practice -n openshift-virt-lab -o jsonpath='{.status.interfaces}{"\n"}'
```

Done when the endpoint has an address and the interface status shows an IP.

## 6. Blank disk

```bash
oc apply -f manifests/examples/datavolume-blank.yaml
oc get dv,pvc -n openshift-virt-lab
```

Done when the DataVolume phase is `Succeeded` and the PVC is `Bound`. If it stays `Pending`, describe the PVC and fix StorageClass or access mode before trying the registry import.

## 7. Live migration

Needs two worker nodes that can run the guest.

```bash
virtctl start fedora-practice -n openshift-virt-lab
virtctl migrate fedora-practice -n openshift-virt-lab
oc get virtualmachineinstancemigration -n openshift-virt-lab
```

Done when the migration phase is `Succeeded`. Record the source and target node names in your notes.

## 8. Clean up

```bash
oc delete -f manifests/examples/datavolume-blank.yaml --ignore-not-found
oc delete -k manifests/lab
oc get ns openshift-virt-lab
```

Done when the namespace is gone.
