package main

import (
	"fmt"
)

type DnsLatencyCheck struct {
	ResolverID      string
	MeasuredLatency float64
	MaxLatency      float64
	WithinSla       bool
}

func evaluateLatencySla(id string, measured, maxLat float64) DnsLatencyCheck {
	return DnsLatencyCheck{
		ResolverID:      id,
		MeasuredLatency: measured,
		MaxLatency:      maxLat,
		WithinSla:       measured <= maxLat,
	}
}

func main() {
	res := evaluateLatencySla("dns-ad-hq-001", 4.8, 15.0)
	fmt.Printf("go_dns_probe id=%s measured_ms=%.2f max_ms=%.2f within_sla=%t\n",
		res.ResolverID, res.MeasuredLatency, res.MaxLatency, res.WithinSla)
}
