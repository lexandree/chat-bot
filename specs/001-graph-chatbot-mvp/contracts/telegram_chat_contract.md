# Contract: Telegram chat interaction

## Purpose

Define the expected behavior for the Telegram-facing chatbot loop in the MVP.

## Inbound interaction contract

### Accepted message types
- Direct mention of the bot in the target group.
- Direct reply to a bot message.
- Approved command messages for memory or moderation support.

### Required input fields
- `message_id`
- `user_id`
- `chat_id`
- `timestamp`
- `raw_text`
- `reply_to_message_id` when present
- `language_hint` when available from platform or preprocessing

## Processing contract

1. Verify the message is within an allowed chat context.
2. Resolve user identity and membership state.
3. Load scoped user memory if available and allowed.
4. Run retrieval and grounding workflow.
5. If evidence is sufficient, return an answer with citations.
6. If evidence is insufficient or contradictory, ask a clarifying question or
   state uncertainty.
7. Persist operational logs and permitted memory updates.

## Outbound response contract

### Answer response
- Must contain a concise answer.
- Must contain at least one supporting citation or explicit reference when making
  substantive legal or procedural claims.
- Must contain a next-step or decision-relevant guidance statement when possible.
- Must not cite unverified community claims as trusted guidance.

### Clarification response
- Must state what information is missing.
- Must ask for only the next information needed to continue grounding.
- Must not fabricate certainty or overstate applicability.

### Memory command response
- `/compress`: confirm that long-term context has been condensed.
- `/delete`: confirm that retained memory has been deleted and will no longer be
  used in future responses.

## Failure contract

- If the user is outside the allowed scope, return a short access or scope notice.
- If retrieval fails internally, return a neutral failure message without exposing
  internals.
- If citations cannot be produced for a substantive claim, the answer must fall
  back to uncertainty or clarification rather than present unsupported guidance.
