#!/bin/bash
cat > /opt/server.py << 'EOF'
import socketserver
import urllib.request


def instance_id():
    """Read this EC2 instance's ID from the metadata service (IMDSv2)."""
    base = "http://169.254.169.254/latest/"
    req = urllib.request.Request(base + "api/token", method="PUT",
          headers={"X-aws-ec2-metadata-token-ttl-seconds": "300"})
    token = urllib.request.urlopen(req, timeout=5).read().decode()
    req = urllib.request.Request(base + "meta-data/instance-id",
          headers={"X-aws-ec2-metadata-token": token})
    return urllib.request.urlopen(req, timeout=5).read().decode()


ID = instance_id()


class Echo(socketserver.StreamRequestHandler):
    def handle(self):
        self.wfile.write(f"Connected to {ID}\n".encode())
        for line in self.rfile:
            self.wfile.write(f"[{ID}] echo: ".encode() + line)


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


Server(("0.0.0.0", 5000), Echo).serve_forever()
EOF

cat > /etc/systemd/system/echo.service << 'EOF'
[Unit]
After=network-online.target
[Service]
ExecStart=/usr/bin/python3 /opt/server.py
Restart=always
[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now echo
