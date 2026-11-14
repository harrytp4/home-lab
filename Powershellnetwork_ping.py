from concurrent.futures import ThreadPoolExecutor, as_completed
import re
import socket
import subprocess


def get_local_ip_and_subnet(default_subnet="192.168.0"):
    """Detect this PC's active local IPv4 address and /24 subnet."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            parts = local_ip.split(".")
            if len(parts) == 4:
                return local_ip, f"{parts[0]}.{parts[1]}.{parts[2]}"
    except Exception:
        pass
    return None, default_subnet


def ping_host_windows(ip):
    """Send 1 quick ping on Windows (-n 1) with a 750ms timeout (-w 750)."""
    result = subprocess.run(
        ["ping", "-n", "1", "-w", "750", ip],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    # On Windows, check for "TTL=" in output to confirm an actual echo reply
    # (as "Destination host unreachable" from local router can still return code 0)
    return ip, ("ttl=" in result.stdout.lower())


def get_arp_table_windows(subnet):
    """Read the Windows ARP cache (arp -a) to get MAC addresses for the subnet."""
    arp_map = {}
    result = subprocess.run(
        ["arp", "-a"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    # Match lines like:   192.168.0.1           aa-bb-cc-dd-ee-ff     dynamic
    pattern = re.compile(
        r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F]{2}(?:-[0-9a-fA-F]{2}){5})\s+(\w+)"
    )
    for line in result.stdout.splitlines():
        match = pattern.search(line)
        if match:
            ip, mac, entry_type = match.groups()
            mac_formatted = mac.replace("-", ":").upper()
            # Ignore broadcast / multicast MACs
            if ip.startswith(subnet + ".") and not ip.endswith(".255") and mac_formatted != "FF:FF:FF:FF:FF:FF":
                arp_map[ip] = mac_formatted
    return arp_map


def get_local_mac_windows(local_ip):
    """Get this PC's own MAC address via ipconfig /all."""
    if not local_ip:
        return "This PC"
    result = subprocess.run(
        ["ipconfig", "/all"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    current_mac = None
    for line in result.stdout.splitlines():
        mac_match = re.search(r"Physical Address[\.\s]*:\s*([0-9A-Fa-f]{2}(?:-[0-9A-Fa-f]{2}){5})", line)
        if mac_match:
            current_mac = mac_match.group(1).replace("-", ":").upper()
        if local_ip in line and current_mac:
            return f"{current_mac} (This PC)"
    return "This PC"


def main():
    local_ip, subnet = get_local_ip_and_subnet(default_subnet="192.168.0")

    print(f"🔍 Scanning subnet {subnet}.1 to {subnet}.254 on Windows...\n")

    # Step 1: Ping all 254 IPs in parallel to populate the Windows ARP cache quickly
    ping_responders = set()
    ips = [f"{subnet}.{host}" for host in range(1, 255)]

    with ThreadPoolExecutor(max_workers=64) as executor:
        futures = [executor.submit(ping_host_windows, ip) for ip in ips]
        for future in as_completed(futures):
            ip, is_alive = future.result()
            if is_alive:
                ping_responders.add(ip)

    # Step 2: Read MAC addresses from the Windows ARP table
    # (Even devices whose firewall blocks ping still respond to ARP on the local Wi-Fi!)
    arp_devices = get_arp_table_windows(subnet)

    # Combine all discovered IPs (ping responders + ARP entries)
    all_active_ips = set(arp_devices.keys()) | ping_responders
    if local_ip and local_ip.startswith(subnet + "."):
        all_active_ips.add(local_ip)

    sorted_ips = sorted(all_active_ips, key=lambda x: int(x.split(".")[-1]))

    print(f"{'STATUS':<12} {'IP ADDRESS':<16} {'MAC ADDRESS'}")
    print("-" * 52)

    for ip in sorted_ips:
        if ip == local_ip:
            mac = get_local_mac_windows(local_ip)
        else:
            mac = arp_devices.get(ip, "Unknown (No ARP entry)")
        print(f"✅ [ONLINE]  {ip:<16} {mac}")

    print(f"\n🎉 Scan complete! Found {len(sorted_ips)} active device(s) on your network.")


if __name__ == "__main__":
    main()
