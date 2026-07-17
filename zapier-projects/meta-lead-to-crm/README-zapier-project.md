# Meta Lead-to-CRM Automation with AI Email Response

**Stack:** Zapier · Airtable · Google Gemini · Gmail · Slack

A multi-step Zap that captures leads from a Facebook Lead Ad form and runs them through a full intake pipeline — storing the record, generating and sending a personalized reply, and notifying the team.

---

## How it works

```
Facebook Lead Ad -> Airtable -> Gemini (generate reply) -> Formatters (split subject / body / date) -> Gmail -> Slack
```

1. **Trigger — Facebook Lead Ad**: fires whenever a new lead submits the ad form.
2. **Airtable — Create Record**: stores the lead as a structured record in the CRM, mapping each form field to the correct column.
3. **Google Gemini — Send Prompt**: generates a personalized email reply based on the lead's submitted details.
4. **Formatter — Separate Email Subject**: extracts the subject line from Gemini's generated output.
5. **Formatter — Separate Email Body**: extracts the email body from the generated output.
6. **Formatter — Date / Time**: formats the submission timestamp into a clean, consistent format.
7. **Gmail — Send Email**: sends the formatted reply to the lead, using the separated subject and body in the correct fields.
8. **Slack — Send Channel Message**: posts an alert to the team channel so everyone is notified in real time of each new submission.

## Why the Formatter steps matter

Gemini returns the reply as a single block of generated text. Gmail needs the **subject** and **body** as separate fields, and the timestamp in a consistent format. The three Formatter steps split and clean that output so each piece lands in the right place — without them, the email would be malformed. This is the kind of data-shaping that makes a multi-tool automation actually work end to end.

## Concepts demonstrated

- Multi-system integration (5 external services connected into one flow)
- Webhook-triggered automation
- Field mapping into a CRM
- AI integration for content generation (Google Gemini)
- Parsing and reshaping AI output into structured fields
- Team notifications

## Screenshots

**Full Zap overview**

![Workflow overview](./1-workflow-overview.png)

**Trigger — Facebook Lead Ad**

![Trigger](./2-trigger-fb.png)

**Airtable — record creation**

![Airtable record](./3-airtable-record-creation.png)

**Google Gemini — email generation**

![AI email config](./4-ai-email-config.png)

**Formatter — separate email subject**

![Email subject](./5-email-subject-separator.png)

**Formatter — separate email body**

![Email body](./6-email-body-separator.png)

**Formatter — date / time formatting**

![Submission time](./7-form-submission-time-separator.png)

**Gmail — send reply config**

![Email reply](./8-email-reply-config.png)

**Slack — team notification**

![Slack notification](./9-slack-notification-config.png)
