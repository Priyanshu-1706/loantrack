# AI Usage Documentation

## AI Tools Used

- ChatGPT
- Claude

## Areas Where AI Assistance Was Used

- Understanding assignment requirements and breaking work into tasks.
- Guidance on Docker, Docker Compose and Kubernetes commands.
- Troubleshooting deployment and configuration issues.
- Explaining Git branching, commits and Pull Request workflows.
- Preparing project documentation and evidence descriptions.

## AI Assistance and Verification

| Task | AI Tool | Accepted As-Is? | Changes / Verification |
|---|---|---|---|
| Assignment breakdown | ChatGPT, Claude | Partially | Reviewed requirements and adjusted the implementation plan. |
| Docker configuration | ChatGPT, Claude | Partially | Tested Docker builds and Compose services before accepting changes. |
| Kubernetes manifests | ChatGPT, Claude | Partially | Verified deployments, probes, services, PVCs and resource limits using kubectl. |
| Troubleshooting | ChatGPT, Claude | No, not blindly | Checked logs and command outputs before applying fixes. |
| Documentation | ChatGPT, Claude | Partially | Updated documentation to match actual project behavior and test results. |
| Git workflow | ChatGPT, Claude | Partially | Verified branches, pull requests, commits and release tags on GitHub. |

## Examples of AI Limitations and Human Verification

1. An AI-assisted deployment review initially treated a successful deployment on the existing Minikube cluster as sufficient proof of a fresh-cluster deployment. I identified that distinction and kept fresh-cluster testing as a separate pending verification.

2. An AI-assisted evidence review described three backend replicas, but the latest `kubectl get all` output showed two ready replicas. The runtime output was treated as the source of truth, and the evidence needs to be updated after final three-replica verification.

## Final Verification

- Commands were executed and their outputs were checked.
- Application behavior was tested using Docker Compose and Minikube.
- Kubernetes scaling, self-healing, rolling update, rollback and database persistence were tested.
- Database outage and recovery behavior was verified.
- AI-generated suggestions were reviewed rather than blindly accepted.

AI tools were used for assistance and guidance. Final implementation decisions and verification were performed through practical testing.