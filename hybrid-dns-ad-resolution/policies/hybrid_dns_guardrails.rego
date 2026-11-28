package dns.hybrid

import rego.v1

default allow_dns_spec := false

allow_dns_spec if {
	input.provider in {
		"ad-forwarder-pool",
		"cloud-private-resolver",
		"split-horizon-router",
		"dnssec-key-signer"
	}
	input.protocol in {
		"DNS_UDP_TCP_53",
		"DOT_853",
		"DOH_443",
		"AD_RPC_TCP_UDP"
	}
	input.node_count >= 2
	input.node_count <= 32
	input.quorum_nodes_online >= 1
	input.configured_ttl_sec >= input.min_ttl_floor_sec
	input.replication_lag_sec <= input.max_replication_lag_sec
	is_boolean(input.dnssec_validated)
	is_boolean(input.ad_trust_healthy)
}
