use std::env;

fn main() {
    let args: Vec<String> = env::args().collect();
    let resolver_id = args.get(1).map(|s| s.as_str()).unwrap_or("dns-sec-ad-010");
    let ttl_sec: u64 = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(300);
    let min_ttl: u64 = args.get(3).and_then(|s| s.parse().ok()).unwrap_or(60);
    println!(
        "rust_zone_signer id={} ttl_sec={} min_ttl_sec={} within_sla={}",
        resolver_id,
        ttl_sec,
        min_ttl,
        ttl_sec >= min_ttl && ttl_sec >= 30
    );
}
