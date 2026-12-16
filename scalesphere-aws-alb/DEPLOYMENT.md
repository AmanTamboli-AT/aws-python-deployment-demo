# Deployment guide (ap-south-1)

## 1. Security groups (default VPC)
| Name | Inbound | Source |
| --- | --- | --- |
| alb-sg | HTTP 80 | 0.0.0.0/0 |
| web-sg | HTTP 80 | alb-sg |
| web-sg | SSH 22 | com.amazonaws.ap-south-1.ec2-instance-connect |

## 2. Web server
Launch `web-base`: Amazon Linux 2023, free-tier eligible type, `web-sg`, public IP enabled. Paste `setup.sh` into **Advanced details > User data**. To check it, temporarily allow HTTP from My IP and open `http://<public-ip>`.

## 3. AMI and Launch Template
1. Actions > Image and templates > Create image: `web-ami`.
2. Launch Template `web-template`: `web-ami`, same instance type, `web-sg`, detailed monitoring enabled, no user data.

## 4. Target Group and ALB
1. Target Group `web-tg`: Instances, HTTP 80, health check `/health.html`, no targets registered.
2. ALB `web-alb`: internet-facing, two or more Availability Zones, `alb-sg`, listener HTTP 80 to `web-tg`.

## 5. Auto Scaling Group
1. `web-asg` using `web-template`, same Availability Zones.
2. Attach `web-tg`, turn on ELB health checks.
3. Desired 2, minimum 2, maximum 4.
4. Target tracking: average CPU 40%, warmup 120 seconds.

When both targets are healthy, terminate `web-base`.

## 6. Tests
- Open `http://<alb-dns-name>` and refresh: the instance ID should change.
- Copy `load-test.sh` contents into a terminal on both instances and watch the group's Activity tab.
- Run `sudo systemctl stop httpd` on one instance and watch it get replaced.

## 7. Clean up
Delete the Auto Scaling Group, ALB, Target Group, Launch Template and `web-base`, then deregister the AMI and delete its snapshot.
