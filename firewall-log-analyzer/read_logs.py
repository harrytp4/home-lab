noise = ("224.0.0.1", "224.0.0.22", "224.0.0.251", "255.255.255.255", "192.168.0.255")

with open("/var/log/remotelogs/10.10.10.1.log", "r") as file:
    for line in file:
        if "filterlog" in line and "block" in line:
            parts = line.split(",")
            source_ip = parts[18]
            dest_ip = parts[19]
            if dest_ip not in noise:
                print(f"Blocked: {source_ip} -> {dest_ip}")
      





