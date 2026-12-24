# Testing Github change and revert

file = open("/var/log/remotelogs/10.10.10.11.log.1")

for line in file:
    if "%LINK" in line or "%LINEPROTO" in line or "%SYS" in line:
        print(line.strip())