# EchoScale: High-Performance TCP Server with NLB and Auto Scaling

A Python TCP echo server on Amazon EC2, designed to run behind a Network Load Balancer (NLB) with an Auto Scaling Group. Each reply includes the ID of the instance that served it, so load distribution is visible.

## Objective

Deploy an application that uses a Network Load Balancer for high-performance, low-latency traffic, and show how multiple EC2 instances handle incoming requests.

## Architecture

```mermaid
flowchart LR
    C[Client] -->|TCP 5000| N[Network Load Balancer]
    N --> T[Target Group]
    T --> A[EC2 instance 1]
    T --> B[EC2 instance 2]
    S[Auto Scaling Group: 2 to 4] -.manages.-> A
    S -.manages.-> B
```

## AWS services

Amazon EC2, Network Load Balancer, Auto Scaling Group, Target Groups and Security Groups.

## Files

| File | Purpose |
|---|---|
| `server.py` | TCP echo server |
| `client.py` | Opens 10 connections through the NLB |
| `user-data.sh` | Installs and starts the server on each instance |

## Deployment (region: ap-south-1)

1. **Security group** `nlb-app-sg` (default VPC): allow TCP 5000 from `0.0.0.0/0`, and SSH 22 from the prefix list `com.amazonaws.ap-south-1.ec2-instance-connect`.
2. **Launch template** `nlb-app-template`: Amazon Linux 2023, `t3.micro`, key pair `nlb-project-key`, security group `nlb-app-sg`. Paste `user-data.sh` into *Advanced details → User data*.
3. **Target group** `nlb-target-group`: type Instances, TCP 5000, TCP health check. Register no targets.
4. **Load balancer** `nlb-project-lb`: Network, internet-facing, at least 2 Availability Zones, security group `nlb-app-sg` (remove `default`), listener TCP 5000 forwarding to the target group. Then enable cross-zone load balancing.
5. **Auto Scaling Group** `nlb-asg`: use the launch template and the same zones, attach the target group, enable ELB health checks, set desired 2, minimum 2, maximum 4, and add a target tracking policy at 50% average CPU.

## Testing

When the targets are healthy, run:

```bash
python client.py <NLB-DNS-name>
```

Expected output format:

```text
Connected to i-xxxxxxxxxxxx
[i-xxxxxxxxxxxx] echo: hello 0
```

- **Self-healing:** terminate an instance and check that a replacement becomes healthy.
- **Scaling:** run this on both instances, then check the ASG activity history.

```bash
for i in $(seq $(nproc)); do timeout 600 yes > /dev/null & done
```

## ALB vs NLB

| Point | ALB | NLB |
|---|---|---|
| OSI layer | 7 (application) | 4 (transport) |
| Protocols | HTTP, HTTPS, gRPC | TCP, UDP, TLS |
| Routing | Path, host, headers | By connection |
| Latency | Higher | Very low |
| Static IP per zone | No | Yes |
| Best for | Websites, APIs | Gaming, IoT, streaming, custom TCP |

**Why NLB here:** the application uses raw TCP rather than HTTP, which an ALB cannot serve. The NLB forwards connections without reading their contents, keeping latency low.

## Clean up

Delete in this order to avoid charges: Auto Scaling Group, load balancer, target group, launch template, security group.
