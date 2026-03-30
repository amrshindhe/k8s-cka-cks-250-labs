## Level 97: StatefulSet Pods Share One PVC

StatefulSets use `volumeClaimTemplates` to automatically create a unique PVC for each pod. The PVC is named `<template-name>-<pod-name>`. This is fundamental to StatefulSet design - each replica gets its own stable, independent storage identity.