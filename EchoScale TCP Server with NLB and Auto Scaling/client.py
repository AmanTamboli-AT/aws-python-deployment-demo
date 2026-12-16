import socket
import sys

if len(sys.argv) != 2:
    sys.exit("Usage: python client.py <NLB-DNS-name>")

for i in range(10):
    with socket.create_connection((sys.argv[1], 5000), timeout=5) as s:
        f = s.makefile("rw")
        print(f.readline().strip())
        f.write(f"hello {i}\n")
        f.flush()
        print(f.readline().strip())
