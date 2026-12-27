# Architecture

OpenShift Virtualization runs KubeVirt inside the cluster. Virtual machines are pods with a `virt-launcher` container and a QEMU process. The same scheduler, services, and routes used by containers apply to guests.

```mermaid
flowchart TD
  admin[Admin oc or virtctl] --> vm[VirtualMachine]
  vm --> virtController[virt-controller]
  virtController --> vmi[VirtualMachineInstance]
  vmi --> launcher[virt-launcher pod]
  launcher --> qemu[QEMU guest]
  hco[HyperConverged] --> virtController
  hco --> cdi[CDI importer]
  hco --> ssp[SSP and common templates]
  cdi --> pvc[PVC root disk]
  pvc --> launcher
```

## Objects you will see

| Object | API | Role |
| --- | --- | --- |
| `Subscription` `hco-operatorhub` | `operators.coreos.com/v1alpha1` | Installs the operator from `redhat-operators`, channel `stable`. |
| `HyperConverged` `kubevirt-hyperconverged` | `hco.kubevirt.io/v1` | One cluster-wide config. The operator copies it into KubeVirt, CDI, and network addons. Edit this object, not the operand CRs. |
| `VirtualMachine` | `kubevirt.io/v1` | Desired guest. Survives stop. |
| `VirtualMachineInstance` | `kubevirt.io/v1` | Running guest. Created from the VM when the run strategy says so. |
| `VirtualMachineInstancetype` | `instancetype.kubevirt.io/v1beta1` | CPU and memory. The VM cannot override these. |
| `VirtualMachinePreference` | `instancetype.kubevirt.io/v1beta1` | Defaults such as disk bus, applied only where the VM left the field empty. |
| `DataVolume` | `cdi.kubevirt.io/v1beta1` | CDI import into a PVC. |

On OpenShift Virtualization 4.21 and earlier, `HyperConverged` is `hco.kubevirt.io/v1beta1`. From 4.22 the served version is `hco.kubevirt.io/v1`. Check with:

```bash
oc api-resources | grep -i hyperconverged
oc explain hyperconverged
```

## Run strategy

`spec.running` is obsolete. Set `spec.runStrategy`:

| Value | Behavior |
| --- | --- |
| `Halted` | No VMI. This repo's lab VM uses this so apply is quiet. |
| `Always` | VMI is recreated if it disappears. `virtctl stop` changes the strategy to `Halted`. |
| `RerunOnFailure` | Restart only after a failure, not after a clean shutdown. |
| `Manual` | `virtctl start`, `stop`, and `restart` do not change the strategy. |

`virtctl start` on a `Halted` VM switches it to `Always`.

## Eviction

`spec.template.spec.evictionStrategy` controls node drain:

| Value | Behavior |
| --- | --- |
| `LiveMigrate` | Move the guest. Blocks a drain that cannot migrate it. |
| `LiveMigrateIfPossible` | Migrate when possible, otherwise restart. The lab VM uses this. |
| `None` | Restart on another node. Memory and sessions are lost. |

Live migration needs a second schedulable node and storage the destination can use. A `containerDisk` is pulled again on the destination. A PVC must be `ReadWriteMany` for a true live migration.
