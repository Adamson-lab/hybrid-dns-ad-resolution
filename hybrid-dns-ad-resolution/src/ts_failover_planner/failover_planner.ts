export interface HybridDnsPlan {
  resolverId: string;
  targetQps: number;
  measuredQps: number;
  replicationLagSec: number;
  maxReplicationLagSec: number;
}

export function evaluateFailoverPlan(plans: HybridDnsPlan[]) {
  return plans.map((p) => ({
    resolverId: p.resolverId,
    qpsHeadroom: p.measuredQps - p.targetQps,
    replicationHeadroomSec: p.maxReplicationLagSec - p.replicationLagSec,
    readyForResolution: p.measuredQps >= p.targetQps && p.replicationLagSec <= p.maxReplicationLagSec,
  }));
}

const sample: HybridDnsPlan[] = [
  {
    resolverId: "dns-ad-hq-001",
    targetQps: 25000,
    measuredQps: 29400,
    replicationLagSec: 12,
    maxReplicationLagSec: 120,
  },
  {
    resolverId: "dns-cld-aws-004",
    targetQps: 40000,
    measuredQps: 46500,
    replicationLagSec: 8,
    maxReplicationLagSec: 90,
  },
];

for (const row of evaluateFailoverPlan(sample)) {
  console.log(
    `ts_failover_planner id=${row.resolverId} ready=${row.readyForResolution} qps_headroom=${row.qpsHeadroom} rep_headroom_sec=${row.replicationHeadroomSec}`
  );
}
