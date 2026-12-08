# Hardened Multi-Tier AWS Infrastructure & DevSecOps Pipeline

Automated, security-hardened AWS web infrastructure provisioned with **Terraform**, validated via **GitHub Actions + tfsec**, and managed without SSH using **AWS Systems Manager (SSM)**.

## Architecture

```mermaid
flowchart TB
    User([End User / Browser]) -->|HTTP :80| IGW[Internet Gateway]
    Admin([Infrastructure Engineer]) -->|IAM Auth| SSM[AWS Systems Manager<br/>Session Manager]

    subgraph VPC["AWS VPC (10.0.0.0/16)"]
        IGW --> ALB

        subgraph PublicSubnets["Public Subnets (AZ-1 & AZ-2)"]
            ALB["Application Load Balancer<br/>(SG: Allow :80 from 0.0.0.0/0)"]
        end

        subgraph PrivateSubnets["Private Subnets (AZ-1 & AZ-2)"]
            ALB -->|HTTP :8080| EC2["Hardened EC2 (AL2023)<br/>• No Public IP / No SSH (:22)<br/>• IMDSv2 Enforced<br/>• Python App (User: nobody)<br/>(SG: Allow :8080 from ALB SG)"]
            VPCE["SSM VPC Interface Endpoints<br/>(ssm, ssmmessages, ec2messages)<br/>(SG: Allow :443 from VPC)"]
            EC2 <-->|Private HTTPS :443| VPCE
        end
    end

    SSM <-->|Encrypted Tunnel| VPCE
    EC2 -.->|Assumes Role| IAM[IAM Instance Profile<br/>AmazonSSMManagedInstanceCore]
```

Key Security & Compliance Controls (NIST / CIS Aligned)

• Network Segmentation: Compute resides in isolated private subnets with zero public IP assignment; only the ALB sits in public subnets.
• Zero-SSH Bastionless Access: Inbound port 22 is completely closed; administrative access uses IAM-authenticated SSM Session Manager over private VPC Interface Endpoints.
• Least Privilege & Metadata Hardening: Enforces IMDSv2 (http_tokens = "required"), runs the web service as unprivileged nobody, and uses scoped IAM instance profiles.
• DevSecOps CI/CD: GitHub Actions runs tfsec static security analysis, terraform validate, and terraform plan on every PR/push, storing encrypted remote state in S3 with native state locking.

Repository Structure

• terraform/ — Modular IaC (vpc.tf, security.tf, compute.tf, monitoring.tf, main.tf)
• .github/workflows/deploy.yml — Automated tfsec scan and Terraform deployment pipeline
• app/ — Lightweight Python HTTP service and hardened non-root Dockerfile
• docs/RUNBOOK.md — Incident response SOP for troubleshooting 502 Bad Gateway alerts