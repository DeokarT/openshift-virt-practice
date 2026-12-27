# Storage and live migration

## containerDisk vs DataVolume

| Source | Persist across stop? | When the bytes move | Live migrate |
| --- | --- | --- | --- |
| `containerDisk` | No. The disk is ephemeral. | Image pull at VMI start. | Destination pulls the image again. |
| `dataVolume` / PVC | Yes, until the PVC is deleted. | CDI import, often as soon as the VM or DataVolume exists. | Needs `ReadWriteMany`, or the migration fails. |

The lab VM uses `containerDisk` so `oc apply -k manifests/lab` does not import a disk.

Examples, applied only when you mean it:

```bash
oc apply -f manifests/examples/datavolume-blank.yaml
oc get dv,pvc -n openshift-virt-lab
oc describe dv practice-blank -n openshift-virt-lab
```

`manifests/examples/datavolume-registry.yaml` and `manifests/examples/vm-persistent.yaml` pull a Fedora image into a 30Gi PVC. The persistent VM starts the import when the VM is created, even while `runStrategy` is `Halted`.

Watch an import:

```bash
oc get dv -n openshift-virt-lab -w
oc logs -n openshift-virt-lab -l cdi.kubevirt.io/dataImportCron --tail=50
oc get pods -n openshift-virt-lab
```

A stuck `ImportScheduled` or `Pending` DataVolume is usually a missing StorageClass or an access mode the provisioner cannot honor.

## Snapshots

`manifests/examples/vm-snapshot.yaml` is a `VirtualMachineSnapshot`. The snapshot API group has moved across releases. Before apply:

```bash
oc explain virtualmachinesnapshot
oc get volumesnapshotclass
```

Online snapshots need a VolumeSnapshotClass and a guest that can freeze filesystems. If explain shows a different `apiVersion` than `snapshot.kubevirt.io/v1beta1`, edit the example to match.

## Live migration

Requirements:

- At least two nodes where `virt-handler` runs and the VM can schedule.
- Shared storage for PVC disks (`ReadWriteMany`), or a disk the destination can rebuild (`containerDisk`).
- Enough free CPU and memory on the destination for the instance type (1 vCPU, 2Gi for `practice.small`).

Optional policy, limited to this namespace:

```bash
oc apply -f manifests/examples/migration-policy.yaml
oc get migrationpolicy practice-live-migration
```

Migrate the running lab VM:

```bash
virtctl start fedora-practice -n openshift-virt-lab
virtctl migrate fedora-practice -n openshift-virt-lab
oc get vmi fedora-practice -n openshift-virt-lab -o wide
oc get virtualmachineinstancemigration -n openshift-virt-lab
```

`PHASE` `Succeeded` and a new node name means the guest moved. `Failed` with a storage message means the disk is `ReadWriteOnce` and bound to the source node.
