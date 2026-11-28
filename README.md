# Hybrid DNS Resolution with On-Prem Active Directory

Declarative Hybrid DNS Resolution with On-Prem Active Directory across Active Directory DNS forwarder pools (`ad-forwarder-pool`), cloud private DNS resolvers (`cloud-private-resolver`), split-horizon routers (`split-horizon-router`), and DNSSEC/AD replication guards (`dnssec-key-signer`), featuring strict schema and protocol/node/TTL/replication bounds validation, TTL floor, QPS capacity, latency ceiling, AD replication lag, DNSSEC/AD trust, and quorum evaluation, JSON/CSV/JUnit XML/TXT reporting, SHA-256 audit ledger chaining, Terraform modules, OPA Rego guardrails, and implementations across 6 programming languages (Python, Go, Rust, TypeScript, PowerShell, and Bash).

Built and tested on Python 3.11+ (3.12 in container).

## 1. Executive summary

Hybrid DNS resolution across on-premises Active Directory and cloud private zones breaks down when TTLs are set too low or violate floors, query bursts exceed QPS capacity, resolution latency rises above budgets, Active Directory replication lags behind changes, DNSSEC or AD trust checks fail, or resolver node quorum drops below a majority. This repository implements a deterministic hybrid DNS control plane (`hybriddnsctl`) where every resolver and forwarding rule is declared as YAML under `resolvers/*.yaml`, validated against JSON Schema and protocol/node/TTL/replication rules, evaluated across TTL, QPS, latency, replication lag, DNSSEC, AD trust, and quorum gates, exported as provider JSONs, a unified CSV matrix, JUnit XML, and summary text, and chained into a tamper-evident SHA-256 ledger.

## 2. Business context

| Item | Statement |
| --- | --- |
| Problem | Unverified TTLs, QPS capacity, query latency, AD replication lag, DNSSEC/AD trust health, and resolver quorum across hybrid AD and cloud DNS |
| Stakeholders | Identity & Active Directory engineers, cloud network & security architects, SRE/platform teams, CI/CD release owners |
| Drivers | Repeatable hybrid DNS specs in Git, explicit TTL/QPS/latency/replication/quorum checks, JUnit + SHA-256 auditability |
| Constraints | Full validation, evaluation, compilation, doctor checks, and unit/benchmark tests execute offline with zero live AD or cloud credentials |
| Validation scope | Schema & protocol/node/TTL/replication validation, TTL/QPS/latency/replication/DNSSEC/AD trust/quorum evaluation, JUnit/CSV/TXT/JSON export, ledger tamper detection, and unit tests |

## 3. Architecture at a glance

### 1. Hybrid DNS & Active Directory Topology Evolution (Git Graph)

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '17px', 'git0': '#0284C7', 'git1': '#059669', 'git2': '#D97706', 'commitLabelFontSize': '15px'}}}%%
gitGraph
   commit id: "AD-Forest-Init"
   branch cloud-private-dns
   checkout cloud-private-dns
   commit id: "R53-Azure-GCP-Zones"
   checkout main
   merge cloud-private-dns
   branch split-horizon-routing
   checkout split-horizon-routing
   commit id: "DoT-DoH-Steering"
   checkout main
   merge split-horizon-routing
   commit id: "SHA256-Ledger-Attested"
```

### 2. Hybrid DNS Query Resolution Journey (On-Prem AD to Cloud Private Zone)

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '17px'}}}%%
journey
    title Hybrid DNS Query Resolution Path (On-Prem AD to Cloud Private Zone)
    section On-Premises Active Directory
      Client queries corp.adamson.internal: 5: Workstation, Member Server
      Conditional forwarder evaluates rule: 5: AD DNS Forwarder Pool
    section Hybrid Transport & Quorum
      DoT / DoH / AD RPC traverses link: 4: Encrypted Transport
      Quorum & AD replication lag verified: 5: Quorum Gate
    section Cloud Private Resolution & Audit
      Private zone answers A/AAAA/SRV: 5: Cloud Private Resolver
      SHA-256 ledger records evaluation: 5: Audit Ledger
```

### 3. Hybrid DNS Architecture Mindmap

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '17px'}}}%%
mindmap
  root((HYBRID DNS + ON-PREM AD))
    On-Premises AD
      Domain Controllers & SYSVOL
      Conditional Forwarders
      Forest Trusts & Replication Lag
    Cloud Private DNS
      AWS Route 53 Inbound/Outbound
      Azure Private DNS & PrivateLink
      GCP Cloud DNS Private Zones
    Split-Horizon & Security
      Internal vs External Views
      DoT 853 & DoH 443 & DNSSEC
      SHA-256 Tamper-Evident Ledger
```

### 4. Hybrid DNS SLA Risk Matrix (Quadrant View)

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '17px'}}}%%
quadrantChart
    title Hybrid DNS SLA Risk Matrix (QPS & Latency vs Replication Lag)
    x-axis Low Latency / High QPS --> High Latency / Low QPS
    y-axis Low Replication Lag --> High Replication Lag
    quadrant-1 Watch Replication Lag
    quadrant-2 Healthy Hybrid Zone
    quadrant-3 Degraded Throughput
    quadrant-4 Critical Failover Trigger
    AD-HQ-Forwarder: [0.22, 0.25]
    AWS-R53-Inbound: [0.18, 0.16]
    Split-Horizon-Mesh: [0.15, 0.12]
    DR-Failover-Zone: [0.35, 0.42]
```

### 5. Hybrid DNS Verification & Ledger Lifecycle (Timeline)

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '17px'}}}%%
timeline
    title Hybrid DNS Resolution & AD Replication Verification Lifecycle
    Phase 1 : Parse YAML Resolver Specs : Schema & Protocol Allowlist Check
    Phase 2 : Evaluate TTL, QPS & Latency : Check AD Replication & DNSSEC
    Phase 3 : Verify Quorum Majority : Tag Cache & Trust Posture
    Phase 4 : Export JSON, CSV & JUnit : Append SHA-256 Audit Chain
```

All 45 unique Mermaid diagrams (5 core views above plus 40 specialized diagrams) are stored under `diagrams/` (`diagrams/hybrid-dns-topology/`, `diagrams/ad-zone-replication-and-trusts/`, `diagrams/split-brain-and-failover-flows/`, `diagrams/dnssec-and-policy-guardrails/`, and `diagrams/audit-ledger-and-observability/`).

## 4. Key design decisions

| Decision | Choice | Rejected alternative |
| --- | --- | --- |
| Declarative YAML resolver specs | Store hybrid DNS & AD forwarding specs in `resolvers/*.yaml` with strict schema & protocol/node/TTL validation | Manual DNS forwarder edits without repeatable SLA or quorum checks |
| TTL, QPS & latency gates | Fail specs when TTL breaches floor or < 30s, measured QPS < target, or latency > max | Ignoring cache TTL floors, query bursts, or resolution latency |
| Replication lag, DNSSEC, AD trust & quorum gates | Fail specs when AD replication lag exceeds max, DNSSEC or AD trust fails, or quorum is below majority | Trusting unverified AD replication or degraded resolver pools |
| Multi-format reporting + SHA-256 ledger | Export provider JSONs, CSV matrix, JUnit XML, summary TXT, and a chained SHA-256 ledger | Console-only output without CI XML or tamper evidence |

## 5. Scope

- In scope: YAML resolver parsing, schema and protocol/node (`2..32`) / TTL / replication validation, TTL/QPS/latency/replication/DNSSEC/AD trust/quorum evaluation, provider JSON / CSV / JUnit XML / summary TXT compilation, SHA-256 ledger chaining and tamper verification, 5 Terraform modules + stack, OPA Rego guardrails, GitHub Actions CI workflow, 6 programming languages, 45 unique Mermaid diagram files under `diagrams/`, and 54 Markdown documents under `docs/`.
- Out of scope: live Active Directory domain controller or cloud DNS zone mutations, live network packet probes, or external telemetry ingestion.

## 6. Technology stack (6 programming languages)

| Language / Component | Location | Responsibility |
| --- | --- | --- |
| Python 3.11+ | `src/hybriddnsctl/`, `ledger/`, `scripts/`, `tests/` | Core CLI (`validate`, `run`, `compile`), TTL/QPS/latency/replication/DNSSEC/AD trust/quorum evaluator, JUnit/CSV/TXT/JSON exporter, SHA-256 ledger, and unit/benchmark tests |
| Go | `src/go_dns_probe/dns_probe.go` | DNS query latency SLA evaluator |
| Rust | `src/rust_zone_signer/zone_signer.rs` | Zone TTL floor and 30s minimum checker |
| TypeScript | `src/ts_failover_planner/failover_planner.ts` | QPS and AD replication lag headroom calculator |
| PowerShell | `scripts/verify_dns_windows.ps1` | Automated Windows validation, run, compile, doctor, and unit test runner |
| Bash | `scripts/run_polyglot_dns.sh` | POSIX verification runner across Python and optional Go/Rust/Node toolchains |

## 7. Quick start (zero live AD or cloud APIs needed)

```bash
git clone https://github.com/Adamson-lab/hybrid-dns-ad-resolution && cd hybrid-dns-ad-resolution
PYTHONPATH=src python3 -m hybriddnsctl.cli validate
PYTHONPATH=src python3 -m hybriddnsctl.cli run
PYTHONPATH=src python3 -m hybriddnsctl.cli compile
python3 scripts/doctor.py
python3 -m unittest discover -s tests -p "test_*.py" -v
```

## 8. Repository map

| Path | Content |
| --- | --- |
| `resolvers/` | 12 declarative YAML hybrid DNS + AD resolver specs across AD forwarders, cloud private resolvers, split-horizon routers, and DNSSEC guards |
| `src/hybriddnsctl/` | Python CLI (`cli.py`) and TTL/QPS/latency/replication/DNSSEC/AD trust/quorum evaluator (`evaluator.py`) |
| `src/go_dns_probe/`, `src/rust_zone_signer/`, `src/ts_failover_planner/` | Go, Rust, and TypeScript latency, TTL, and QPS/replication headroom modules |
| `ledger/` | Tamper-evident SHA-256 hash chain (`HybridDnsAuditLedger`) |
| `generated/` | Provider-grouped JSON resolver results plus `unified-reports/` (`hybrid-dns-matrix.csv`, `hybrid-dns-junit.xml`, `hybrid-dns-summary.txt`, `hybrid-dns-audit-ledger.json`) |
| `infra/modules/`, `infra/stacks/` | 5 Terraform modules (`ad-dns-forwarder-pool`, `cloud-private-dns-zone`, `split-horizon-router`, `dnssec-key-signer`, `dns-evidence-vault`) and hybrid DNS stack |
| `policies/`, `schema/`, `config/`, `templates/` | OPA Rego guardrails, JSON Schema, system defaults, and JUnit template |
| `scripts/`, `.github/workflows/` | Doctor preflight, evidence collector, Windows PowerShell & Bash runners, and GitHub Actions CI |
| `diagrams/`, `docs/` | 45 unique Mermaid `.mmd` diagrams across 5 subdirectories and 54 docs across 9 subdirectories |
| `tests/`, `benchmarks/` | Unit, SLA/TTL/QPS/latency/replication/DNSSEC/trust/quorum failure, ledger tamper, and benchmark tests |

## 9. Validation status

| Check | Status | Notes |
| --- | --- | --- |
| Schema, protocol/node/TTL/replication validation & resolver evaluation | Tested | Verified via `PYTHONPATH=src python3 -m hybriddnsctl.cli validate` and `tests/test_hybriddnsctl.py` |
| TTL, QPS, latency, replication, DNSSEC/AD trust & quorum evaluation + JUnit/CSV/TXT/JSON export | Tested | Verified via `PYTHONPATH=src python3 -m hybriddnsctl.cli compile` |
| SHA-256 audit ledger tamper detection | Tested | Verified via `tests/test_hybriddnsctl.py` |
| Live `terraform validate` / `opa eval` | Not run here | Requires optional `terraform` and `opa` binaries |

## 10. License

MIT — see `LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `SECURITY.md`. Contact: `favouradamson803@gmail.com`.

## 11. DNS Providers

- `ad-forwarder-pool`: On-premises Active Directory DNS conditional forwarder meshes.
- `cloud-private-resolver`: Cloud private DNS and PrivateLink resolver bridges.
- `split-horizon-router`: Split-brain internal/external view and DR failover routers.
- `dnssec-key-signer`: DNSSEC trust validation and AD replication lag guardrails.

## 12. Supported Protocols & Environments

- Protocols: `DNS_UDP_TCP_53`, `DOT_853`, `DOH_443`, and `AD_RPC_TCP_UDP`.
- Environments: `prod`, `staging`, `dev`, `ad-site`, and `dr-failover`.
- Node count bounds: `2` to `32` resolver nodes per specification.

## 13. Declarative Resolver Specification Schema (`schema/hybrid_dns.schema.json`)

- Enforces 19 required keys (`resolver_id`, `provider`, `environment`, `protocol`, `ad_domain`, `cloud_zone`, `node_count`, `quorum_nodes_online`, `configured_ttl_sec`, `min_ttl_floor_sec`, `target_qps`, `measured_qps`, `max_latency_ms`, `measured_latency_ms`, `replication_lag_sec`, `max_replication_lag_sec`, `dnssec_validated`, `ad_trust_healthy`, `owner_team`) with `additionalProperties: false`.
- Rejects duplicate `resolver_id` entries, invalid enum values, non-boolean flags, or out-of-range numeric thresholds.

## 14. TTL Floor, QPS Capacity & Latency SLA Evaluation

- `ttl_within_sla`: True when `configured_ttl_sec >= min_ttl_floor_sec` and `configured_ttl_sec >= 30`.
- `qps_within_sla`: True when `measured_qps >= target_qps`.
- `latency_within_sla`: True when `measured_latency_ms <= max_latency_ms`.

## 15. Replication Lag, DNSSEC, AD Trust & Quorum Guardrails

- Checks `replication_lag_sec <= max_replication_lag_sec`.
- Requires `dnssec_validated == true`, `ad_trust_healthy == true`, and `quorum_nodes_online >= (node_count // 2) + 1`.

## 16. Compiled Artifacts & Reports (`generated/`)

- Per-provider JSON files written under `generated/<provider>/<resolver_id>.json` with deterministic sorted keys.
- Unified CSV matrix at `generated/unified-reports/hybrid-dns-matrix.csv`.
- CI test report at `generated/unified-reports/hybrid-dns-junit.xml`.
- Human-readable summary at `generated/unified-reports/hybrid-dns-summary.txt`.
- Audit ledger report at `generated/unified-reports/hybrid-dns-audit-ledger.json`.

## 17. SHA-256 Tamper-Evident Audit Ledger (`ledger/dns_chain.py`)

- Each ledger entry hashes `seq|prev_hash|operation|resolver_id|payload_json` using SHA-256, starting from `0` * 64 for sequence `1`.
- `HybridDnsAuditLedger.verify()` validates sequential numbering, previous hash chaining, and payload digests, returning `(False, ...)` if any entry is modified.

## 18. Terraform Modules & Enterprise Stack (`infra/`)

- `infra/modules/ad-dns-forwarder-pool`: Configures Active Directory DNS forwarder node counts (`2..32`).
- `infra/modules/cloud-private-dns-zone`: Configures cloud private zones and target QPS.
- `infra/modules/split-horizon-router`: Configures maximum latency thresholds.
- `infra/modules/dnssec-key-signer`: Configures maximum AD replication lag thresholds.
- `infra/modules/dns-evidence-vault`: Enforces immutable retention (`retention_days >= 90`, default `365`).
- `infra/stacks/hybrid-dns-ad-suite/main.tf`: Composes all 5 modules into a unified topology output.

## 19. OPA Rego Policy Guardrails (`policies/hybrid_dns_guardrails.rego`)

- Defines `allow_dns_spec` in `package dns.hybrid` to verify provider, protocol, node bounds (`2..32`), TTL floor, replication lag, and boolean health flags.

## 20. Polyglot Companion Modules (`src/go_dns_probe`, `src/rust_zone_signer`, `src/ts_failover_planner`)

- Go (`dns_probe.go`): Evaluates `measured_ms <= max_ms`.
- Rust (`zone_signer.rs`): Evaluates TTL floor and minimum 30s threshold.
- TypeScript (`failover_planner.ts`): Evaluates QPS headroom and AD replication lag headroom.

## 21. Operational & Forensic Scripts (`scripts/`)

- `scripts/doctor.py`: Verifies `config/dns_defaults.json`, `schema/hybrid_dns.schema.json`, and `resolvers/*.yaml`.
- `scripts/collect_evidence.py`: Runs validation, artifact compilation, and unit tests, saving `evidence/latest-dns-run.json`.
- `scripts/verify_dns_windows.ps1`: Runs the full Python verification suite on Windows PowerShell.
- `scripts/run_polyglot_dns.sh`: Runs Python checks plus optional Go, Rust, and Node checks on POSIX shells.

## 22. GitHub Actions CI/CD Workflow (`.github/workflows/hybrid-dns-ci.yml`)

- Triggers on pushes to `main` and pull requests with least-privilege `contents: read` permissions.
- Runs `scripts/doctor.py`, `hybriddnsctl.cli validate`, `hybriddnsctl.cli compile`, and `unittest discover`.

## 23. Documentation Suite (`docs/` — 54 Files Across 9 Directories)

- Organized across `01-architecture`, `02-ad-dns-zones-and-replication`, `03-cloud-private-dns-and-resolvers`, `04-conditional-forwarding-and-delegation`, `05-split-brain-and-failover-routing`, `06-dnssec-tsig-and-query-logging`, `07-policy-as-code-and-rego`, `08-polyglot-probes-and-benchmarks`, and `09-operations-and-gamedays` (6 guides per directory).

## 24. Diagram Suite (`diagrams/` — 45 Files Across 5 Directories)

- Organized across `hybrid-dns-topology`, `ad-zone-replication-and-trusts`, `split-brain-and-failover-flows`, `dnssec-and-policy-guardrails`, and `audit-ledger-and-observability` (each `README.md` diagram is also saved as a `.mmd` file).

## 25. Testing & Performance Benchmarks (`tests/test_hybriddnsctl.py`)

- Covers positive/negative validation, TTL/QPS/latency/replication/DNSSEC/AD trust/quorum checks, artifact compilation, SHA-256 ledger tamper detection, and 1,000-iteration evaluation throughput benchmarks.
