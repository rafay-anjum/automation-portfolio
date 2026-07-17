# Rate-Limited CRM Contact Import Pipeline

**Stack:** n8n (self-hosted) · HubSpot v3 REST API · JavaScript

An n8n workflow that bulk-imports contacts into HubSpot while respecting the API's rate limits, so large imports don't get rejected with `429 Too Many Requests` errors.

---

## The problem

HubSpot's API allows a limited number of requests in a given time window (100 requests per 10 seconds). Firing dozens or hundreds of contact-creation requests all at once will hit that ceiling and start failing. This workflow paces the requests so they stay within the limit.

## How it works

```
Code (generate contacts) → SplitInBatches (size 10) → HTTP Request (POST to HubSpot) → Wait (1s) → loop back
```

1. **Code node** — a JavaScript node generates a batch of contact records, each shaped in the n8n item format (`{ json: { ... } }`) with a unique email.
2. **SplitInBatches** — feeds the contacts through in groups of 10 instead of all at once, and loops automatically until every batch is processed.
3. **HTTP Request** — sends each contact to HubSpot's `crm/v3/objects/contacts` endpoint via a POST, authenticated with a Bearer token through header auth. Fields are nested under HubSpot's `properties` schema.
4. **Wait** — pauses 1 second between batches so the workflow stays under the rate limit.
5. **Error handling** — the HTTP node is set to continue on error, so an individual failure (such as a `409` duplicate contact) doesn't stop the whole run.

## Concepts demonstrated

- Batch processing and loop control
- API rate limiting (staying under 100 req / 10s)
- Bearer-token authentication via HTTP header auth
- Transforming data into HubSpot's nested `properties` schema
- Error-tolerant execution

## Files

- [`workflow.json`](./workflow.json) — the exported n8n workflow (importable into any n8n instance)
- Screenshots below

## Screenshots

**Full workflow**
![Workflow overview](./01-workflow-overview.png)

**Code node — contact generation**
![Code node](./02-user-creation-codenode.png)

**SplitInBatches — batch config and loop**
![Batch splitting](./03-batch-splitting-loop-config.png)

**HTTP Request — HubSpot POST config**
![HTTP request config](./04-http-request-config.png)

**Wait node — 1 second between batches**
![Wait node](./05-wait-node-connfig.png)

**Result — contacts created in HubSpot**
![HubSpot contacts](./06-hubspot-contacts.png)

**Successful execution**
![Successful execution](./07-Successful-executions.png)
