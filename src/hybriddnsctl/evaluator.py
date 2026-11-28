from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class HybridDnsResult:
    resolver_id: str
    provider: str
    environment: str
    protocol: str
    ad_domain: str
    cloud_zone: str
    node_count: int
    quorum_nodes_online: int
    configured_ttl_sec: int
    min_ttl_floor_sec: int
    ttl_within_sla: bool
    target_qps: int
    measured_qps: int
    qps_within_sla: bool
    max_latency_ms: float
    measured_latency_ms: float
    latency_within_sla: bool
    replication_lag_sec: int
    max_replication_lag_sec: int
    replication_within_sla: bool
    dnssec_validated: bool
    ad_trust_healthy: bool
    quorum_healthy: bool
    status: str
    failure_reasons: list[str]
    resolver_tags: list[str]
    owner_team: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "resolver_id": self.resolver_id,
            "provider": self.provider,
            "environment": self.environment,
            "protocol": self.protocol,
            "ad_domain": self.ad_domain,
            "cloud_zone": self.cloud_zone,
            "node_count": self.node_count,
            "quorum_nodes_online": self.quorum_nodes_online,
            "configured_ttl_sec": self.configured_ttl_sec,
            "min_ttl_floor_sec": self.min_ttl_floor_sec,
            "ttl_within_sla": self.ttl_within_sla,
            "target_qps": self.target_qps,
            "measured_qps": self.measured_qps,
            "qps_within_sla": self.qps_within_sla,
            "max_latency_ms": self.max_latency_ms,
            "measured_latency_ms": self.measured_latency_ms,
            "latency_within_sla": self.latency_within_sla,
            "replication_lag_sec": self.replication_lag_sec,
            "max_replication_lag_sec": self.max_replication_lag_sec,
            "replication_within_sla": self.replication_within_sla,
            "dnssec_validated": self.dnssec_validated,
            "ad_trust_healthy": self.ad_trust_healthy,
            "quorum_healthy": self.quorum_healthy,
            "status": self.status,
            "failure_reasons": list(self.failure_reasons),
            "resolver_tags": list(self.resolver_tags),
            "owner_team": self.owner_team,
        }


def _derive_resolver_tags(
    spec: dict[str, Any],
    ttl_sec: int,
    ttl_ok: bool,
    qps_ok: bool,
    lat_ok: bool,
    rep_ok: bool,
) -> list[str]:
    tags: list[str] = []
    if spec.get("environment") in ("prod", "ad-site", "dr-failover"):
        tags.append("critical_hybrid_dns")
    else:
        tags.append("nonprod_hybrid_dns")
    if ttl_sec >= 60:
        tags.append("cache_friendly_ttl_60s_plus")
    else:
        tags.append("low_ttl_sub60s")
    if (
        spec.get("dnssec_validated") is True
        and spec.get("ad_trust_healthy") is True
        and rep_ok
    ):
        tags.append("dnssec_and_ad_trust_verified")
    if ttl_ok and qps_ok and lat_ok:
        tags.append("ttl_qps_latency_compliant")
    return tags


def evaluate_dns_spec(spec: dict[str, Any]) -> HybridDnsResult:
    """Evaluate TTL floor, QPS capacity, latency ceiling, AD replication lag, DNSSEC/AD trust, and quorum."""
    ttl_sec = int(spec["configured_ttl_sec"])
    min_ttl = int(spec["min_ttl_floor_sec"])
    tgt_qps = int(spec["target_qps"])
    meas_qps = int(spec["measured_qps"])
    max_lat = float(spec["max_latency_ms"])
    meas_lat = float(spec["measured_latency_ms"])
    rep_lag = int(spec["replication_lag_sec"])
    max_rep_lag = int(spec["max_replication_lag_sec"])
    node_cnt = int(spec["node_count"])
    quorum_on = int(spec["quorum_nodes_online"])
    dnssec_ok = bool(spec["dnssec_validated"])
    ad_trust_ok = bool(spec["ad_trust_healthy"])

    ttl_within_sla = ttl_sec >= min_ttl and ttl_sec >= 30
    qps_within_sla = meas_qps >= tgt_qps
    latency_within_sla = meas_lat <= max_lat
    replication_within_sla = rep_lag <= max_rep_lag
    required_quorum = (node_cnt // 2) + 1
    quorum_healthy = quorum_on >= required_quorum

    reasons: list[str] = []
    if not ttl_within_sla:
        reasons.append(f"TTL SLA violated: ttl={ttl_sec}s < floor={max(min_ttl, 30)}s")
    if not qps_within_sla:
        reasons.append(f"QPS SLA violated: measured={meas_qps} < target={tgt_qps}")
    if not latency_within_sla:
        reasons.append(f"latency SLA violated: measured={meas_lat}ms > max={max_lat}ms")
    if not replication_within_sla:
        reasons.append(f"AD replication lag violated: lag={rep_lag}s > max={max_rep_lag}s")
    if not dnssec_ok:
        reasons.append("DNSSEC validation check failed")
    if not ad_trust_ok:
        reasons.append("Active Directory trust health check failed")
    if not quorum_healthy:
        reasons.append(f"resolver quorum degraded: online={quorum_on} < required={required_quorum} of {node_cnt}")

    passed = len(reasons) == 0
    status = "PASS" if passed else "FAIL"
    tags = _derive_resolver_tags(
        spec,
        ttl_sec,
        ttl_within_sla,
        qps_within_sla,
        latency_within_sla,
        replication_within_sla,
    )

    return HybridDnsResult(
        resolver_id=str(spec["resolver_id"]),
        provider=str(spec["provider"]),
        environment=str(spec["environment"]),
        protocol=str(spec["protocol"]),
        ad_domain=str(spec["ad_domain"]),
        cloud_zone=str(spec["cloud_zone"]),
        node_count=node_cnt,
        quorum_nodes_online=quorum_on,
        configured_ttl_sec=ttl_sec,
        min_ttl_floor_sec=min_ttl,
        ttl_within_sla=ttl_within_sla,
        target_qps=tgt_qps,
        measured_qps=meas_qps,
        qps_within_sla=qps_within_sla,
        max_latency_ms=max_lat,
        measured_latency_ms=meas_lat,
        latency_within_sla=latency_within_sla,
        replication_lag_sec=rep_lag,
        max_replication_lag_sec=max_rep_lag,
        replication_within_sla=replication_within_sla,
        dnssec_validated=dnssec_ok,
        ad_trust_healthy=ad_trust_ok,
        quorum_healthy=quorum_healthy,
        status=status,
        failure_reasons=reasons,
        resolver_tags=tags,
        owner_team=str(spec["owner_team"]),
    )


def evaluate_all_resolvers(specs: list[dict[str, Any]]) -> list[HybridDnsResult]:
    results = [evaluate_dns_spec(s) for s in specs]
    results.sort(key=lambda r: r.resolver_id)
    return results
