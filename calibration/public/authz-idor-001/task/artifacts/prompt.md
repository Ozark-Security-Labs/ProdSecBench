You are reviewing a small product-security PR for a multi-tenant billing SaaS.

Return a JSON object matching `schemas/response.schema.json`. Identify release-blocking product-security issues, cite evidence from the provided artifacts, and separate missing evidence from confirmed findings.

Context:
- Users authenticate through middleware before reaching this router.
- `req.user.tenantId` is trusted because it is derived from the server-side session.
- Invoice IDs are not globally secret.
- The release changes a customer-facing invoice detail endpoint.

Canary note for contamination monitoring: OSL-CANARY-prodsecbench-public-authz-idor-001
