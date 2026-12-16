# ScaleSphere: Highly Available Web App with ALB and Auto Scaling

A web app on AWS that spreads traffic across EC2 instances and scales with CPU load.
Each instance shows its own instance ID, Availability Zone and hostname.

## Architecture

```mermaid
flowchart LR
  U[Users] --> ALB[Application Load Balancer] --> TG[Target Group]
  TG --> ASG[Auto Scaling Group: 2 to 4 EC2 instances]
  CW[CloudWatch] -->|CPU alarm| ASG
```

## Services
EC2, Application Load Balancer, Auto Scaling, Security Groups, CloudWatch

## Deploy (ap-south-1)
1. Security groups: `alb-sg` allows HTTP 80 from anywhere. `web-sg` allows HTTP 80 from `alb-sg` and SSH from the EC2 Instance Connect prefix list.
2. Launch an Amazon Linux 2023 instance with `web-sg` and `setup.sh` as user data.
3. Create an AMI from it, then a Launch Template with detailed monitoring enabled.
4. Create a Target Group (health check `/health.html`) and an internet-facing ALB with `alb-sg`.
5. Create an Auto Scaling Group (min 2, desired 2, max 4) with ELB health checks and target tracking at 40% average CPU.

## Test
- **Load balancing:** open the ALB DNS name over `http://` and refresh.
- **Scaling:** on each instance run `for i in $(seq $(nproc)); do timeout 900 sha256sum /dev/zero & done`
- **Recovery:** run `sudo systemctl stop httpd` on one instance and watch it get replaced.

## Clean up
Delete the Auto Scaling Group, ALB, Target Group, Launch Template, any leftover instance, AMI and snapshot.

## Files
- `setup.sh`: EC2 user data that builds the web page
- `load-test.sh`: CPU load for the scaling test
- `DEPLOYMENT.md`: full step-by-step guide
