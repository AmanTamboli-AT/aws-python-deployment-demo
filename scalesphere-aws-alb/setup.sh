#!/bin/bash
dnf install -y httpd

cat > /usr/local/bin/make-page.sh <<'SCRIPT'
#!/bin/bash
TOKEN=$(curl -s -X PUT http://169.254.169.254/latest/api/token -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
meta() { curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/$1; }
ID=$(meta instance-id)
AZ=$(meta placement/availability-zone)
HUE=$(( $(echo -n "$ID" | cksum | cut -d' ' -f1) % 360 ))

cat > /var/www/html/index.html <<HTML
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$ID</title>
<style>
body{margin:0;min-height:100vh;display:grid;place-content:center;text-align:center;padding:1rem;
background:hsl($HUE,65%,28%);color:#fff;font-family:system-ui,sans-serif}
h1{font-size:clamp(1.6rem,7vw,4.5rem);margin:.3em 0;word-break:break-all}
button{font:inherit;padding:.7em 1.4em;border:0;border-radius:6px;cursor:pointer}
</style>
</head>
<body>
<p>This request was served by</p>
<h1>$ID</h1>
<p>Availability Zone: $AZ<br>Hostname: $(hostname)</p>
<p><button onclick="location.reload()">Send another request</button></p>
</body>
</html>
HTML
echo OK > /var/www/html/health.html
SCRIPT
chmod +x /usr/local/bin/make-page.sh

# Rebuild the page on every boot, so copies made from the AMI show their own ID
cat > /etc/systemd/system/make-page.service <<'UNIT'
[Unit]
Description=Build instance info page
After=network-online.target
Wants=network-online.target
Before=httpd.service

[Service]
Type=oneshot
ExecStart=/usr/local/bin/make-page.sh

[Install]
WantedBy=multi-user.target
UNIT

systemctl daemon-reload
systemctl enable --now make-page.service
systemctl enable --now httpd
