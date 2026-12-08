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