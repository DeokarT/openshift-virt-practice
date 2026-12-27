# Networking

## Pod network and masquerade

The lab VM has one interface, `default`, type `masquerade`, on the pod network. The pod gets a cluster IP. The guest gets a private address, and kubevirt DNATs ports listed on the interface. Port 22 is declared so the Service can reach SSH.

```bash
oc get svc fedora-practice -n openshift-virt-lab
oc get vmi fedora-practice -n openshift-virt-lab -o jsonpath='{.status.interfaces}{"\n"}'
```

`bridge` on the pod network puts the pod IP directly on the guest NIC. Use that when you do not want NAT. Do not combine masquerade and bridge on the same network.

## Extra network

`manifests/examples/nad-bridge.yaml` defines a Multus `NetworkAttachmentDefinition` for a linux bridge `br0`. Apply it only when that bridge exists on the nodes. Then add a second interface to the VM template:

```yaml
domain:
  devices:
    interfaces:
      - name: default
        masquerade: {}
      - name: practice-bridge
        bridge: {}
networks:
  - name: default
    pod: {}
  - name: practice-bridge
    multus:
      networkName: practice-bridge
```

`networkName` is `<namespace>/<name>` when the NAD is in another namespace. Same-namespace NADs can use the short name.

## Services

The Service selector `app=fedora-practice` matches the VMI pod labels copied from `spec.template.metadata.labels`. If you remove that label from the template, the Service loses endpoints while the VM object label still looks correct. Check endpoints, not just the VM:

```bash
oc get endpoints fedora-practice -n openshift-virt-lab
```
