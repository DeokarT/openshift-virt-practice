# VM lifecycle

The practice guest is `fedora-practice` in `openshift-virt-lab`.

## Create and inspect

```bash
oc apply -k manifests/lab
oc get vm fedora-practice -n openshift-virt-lab
oc get vm fedora-practice -n openshift-virt-lab -o jsonpath='{.spec.runStrategy}{"\n"}'
```

Expected run strategy: `Halted`. `oc get vmi` should be empty.

## Start, console, stop

```bash
virtctl start fedora-practice -n openshift-virt-lab
oc get vmi,pod -n openshift-virt-lab
virtctl console fedora-practice -n openshift-virt-lab
```

Leave the console with `Ctrl+]`.

Log in as `fedora`. The lab password is `ChangeMe-lab-only` and cloud-init expires it immediately.

```bash
virtctl stop fedora-practice -n openshift-virt-lab
oc get vm,vmi -n openshift-virt-lab
```

After a stop from `Always`, the VM's run strategy becomes `Halted` and the VMI is gone. The VM object, instance type, and preference remain.

## What the manifest is doing

- `instancetype.practice.small` sets 1 vCPU and 2Gi. Putting `resources` under `domain` as well makes admission reject the VM.
- `preference.practice.linux` asks for virtio devices and a 120 second termination grace period.
- `containerDisk` uses `quay.io/kubevirt/fedora-cloud-container-disk-demo`. The image is pulled when the VMI starts, not when the VM is created.
- `masquerade` gives the guest a private IP and DNATs declared ports from the pod network. The Service `fedora-practice` selects pods labeled `app=fedora-practice`.
- `evictionStrategy: LiveMigrateIfPossible` lets a drain migrate the guest when it can, and restart it when it cannot.

## SSH

From a machine that can reach the pod network, or with a port-forward:

```bash
virtctl ssh fedora@fedora-practice -n openshift-virt-lab
```

`virtctl ssh` uses the guest agent when it is present, and can fall back to a local port forward. The demo image may not have the agent on first boot; the serial console is the reliable path.

## Instance types shipped by the operator

After SSP is healthy, the cluster also has common instance types such as `u1.small` and preferences such as `fedora`. Those are cluster scoped:

```bash
oc get virtualmachineclusterinstancetype
oc get virtualmachineclusterpreference
```

To try one, change the lab VM matchers to `kind: VirtualMachineClusterInstancetype` / `VirtualMachineClusterPreference` and drop the namespaced objects. Do not set CPU or memory in the VM spec at the same time.
