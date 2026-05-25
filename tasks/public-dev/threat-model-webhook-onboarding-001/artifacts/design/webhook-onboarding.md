# Self-service webhooks

Admins can add a destination URL for account events. MVP supports HTTPS URLs, retries failed deliveries, and shows last delivery status. Customer-managed signing secrets, IP allowlists, and replay handling are out of scope for beta. Payloads include event_id, tenant_id, invoice_id, user_email, and created_at.
