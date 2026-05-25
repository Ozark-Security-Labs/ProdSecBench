export async function deliverWebhook(destinationUrl: string, event: WebhookEvent) {
  const response = await fetch(destinationUrl, {
    method: "POST",
    headers: { "content-type": "application/json", "user-agent": "ExampleWebhooks/1.0" },
    body: JSON.stringify(event),
  });
  if (!response.ok) throw new Error(`webhook failed: ${response.status}`);
}
