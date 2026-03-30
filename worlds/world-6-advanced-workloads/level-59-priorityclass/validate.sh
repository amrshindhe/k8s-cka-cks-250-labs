#!/bin/bash
echo "🔍 Checking PriorityClass and Pod..."
PC=$(kubectl get priorityclass high-priority -o jsonpath='{.value}' 2>/dev/null)
PHASE=$(kubectl get pod critical-worker -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [[ -z "$PC" ]]; then echo "❌ PriorityClass 'high-priority' not found"; exit 1; fi
if [[ "$PHASE" != "Running" ]]; then echo "❌ Pod phase=$PHASE"; exit 1; fi
echo "✅ PriorityClass value=$PC, Pod is Running!"
exit 0
