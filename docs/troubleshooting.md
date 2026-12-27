# Troubleshooting

Run these from a current `oc` context. None of them change the cluster.

## Operator

```bash
oc get csv -n openshift-cnv
oc get subscription,installplan -n openshift-cnv
oc get hyperconverged -n openshift-cnv
oc get pods -n openshift-cnv
oc describe hyperconverged kubevirt-hyperconverged -n openshift-cnv
```

| What you see | What it usually means |
| --- | --- |
| CSV `Pending` | Catalog source unreachable, or an InstallPlan waiting for approval. |
| HyperConverged `Degraded=True` | An operand is unhealthy. Read `oc describe` conditions and the operand pods. |
| CRD not found on apply of HyperConverged | Subscription has not finished. Wait for CSV `Succeeded`. |
| Install in a namespace other than `openshift-cnv` | Unsupported. Delete it and install in `openshift-cnv`. |

## VM will not start

```bash
oc describe vm fedora-practice -n openshift-virt-lab
oc describe vmi fedora-practice -n openshift-virt-lab
oc get pod -n openshift-virt-lab -o wide
oc describe pod -n openshift-virt-lab -l app=fedora-practice
```

| What you see | What it usually means |
| --- | --- |
| `Insufficient cpu` or `Insufficient memory` | Instance type asks for more than the nodes have free. |
| `ImagePullBackOff` | `quay.io` is blocked, or the containerDisk tag is gone. Edit the image. |
| Instance type conflict | VM spec also sets CPU or memory. Remove `domain.resources`. |
| VMI `Scheduling` forever | Node selector, taint, or CPU model the nodes cannot provide. |
| DataVolume `Pending` | No StorageClass, or access mode not supported. PVC disks only. |

## Migration failed

```bash
oc get virtualmachineinstancemigration -n openshift-virt-lab
oc describe virtualmachineinstancemigration -n openshift-virt-lab
oc get pvc -n openshift-virt-lab -o custom-columns=NAME:.metadata.name,MODE:.status.accessModes,PHASE:.status.phase
```

`ReadWriteOnce` PVCs do not live-migrate. Use `containerDisk`, or a StorageClass that provides `ReadWriteMany`.

## Useful one-liners

```bash
oc api-resources | grep -E 'virtualmachine|datavolume|hyperconverged|instancetype'
virtctl version
oc get vm,vmi,dv,pvc -n openshift-virt-lab
oc get events -n openshift-virt-lab --sort-by=.lastTimestamp
```
