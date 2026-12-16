# IAM for the demo agent

1. IAM console → Roles → Create role → Custom trust policy → paste `agent-trust-policy.json` (replace the placeholders).
2. Add an inline policy from `agent-permissions-policy.json`. For a real project, narrow `Resource` to the exact model or inference profile ARN you use (least privilege).
3. Copy the role ARN into `AGENT_ROLE_ARN`.

Your own user (the one running the scripts) needs `bedrock:*Agent*` actions for setup and `bedrock:InvokeAgent` to call it; use an admin or a course sandbox account, and run `python -m bedrock.cleanup` when finished.
