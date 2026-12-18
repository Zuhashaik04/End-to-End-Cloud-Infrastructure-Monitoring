# AWS IAM Least-Privilege Configuration

Never embed static AWS access keys (`AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY`) inside EC2 instances or source files. Use **IAM Roles** for EC2 and **OIDC / scoped deployment roles** for GitHub Actions.

## 1. EC2 Instance Role (`cloudops-ec2-role`)

### Trust Policy

Allows `ec2.amazonaws.com` to assume the role.

### Attached Permissions

1. **Managed Policy:** `AmazonSSMManagedInstanceCore` (enables secure shell access without exposing port 22).
2. **Inline Policy (`cloudops-ecr-pull-policy`):** Scoped strictly to pulling images from the project's ECR repository:
   - `ecr:GetAuthorizationToken` on `*` (AWS API requirement for auth token retrieval)
   - `ecr:BatchCheckLayerAvailability`, `ecr:GetDownloadUrlForLayer`, `ecr:BatchGetImage` scoped to `arn:aws:ecr:<REGION>:<ACCOUNT_ID>:repository/cloud-ops-app`

## 2. CI/CD Deployment Role (`cloudops-github-actions-role`)

For GitHub Actions pushing container images to ECR:

- Grant `ecr:GetAuthorizationToken` on `*`.
- Grant `ecr:BatchCheckLayerAvailability`, `ecr:CompleteLayerUpload`, `ecr:InitiateLayerUpload`, `ecr:PutImage`, `ecr:UploadLayerPart`, `ecr:DescribeImages` **only** on `arn:aws:ecr:<REGION>:<ACCOUNT_ID>:repository/cloud-ops-app`.
- Prefer GitHub OIDC federation (`aws-actions/configure-aws-credentials@v4` with `role-to-assume`) over long-lived IAM user keys.
