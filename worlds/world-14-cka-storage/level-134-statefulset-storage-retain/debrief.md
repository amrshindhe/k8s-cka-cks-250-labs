## Level 134: StatefulSet PVC Retention

When a StatefulSet is deleted (without --cascade=foreground), PVCs are preserved. Recreating the StatefulSet with the same name and volumeClaimTemplates spec will automatically rebind to existing PVCs named `<template-name>-<statefulset-name>-<ordinal>`. This is the safe data recovery pattern.