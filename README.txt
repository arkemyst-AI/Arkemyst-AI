Facebook Messenger auto-reply example (Node.js 22+)

1. Copy .env.example to .env and fill in real values privately.
   Set GRAPH_API_VERSION to a version supported by your Meta app.
2. Run: node --env-file=.env server.mjs
3. Deploy as a continuously running Node web service with public HTTPS.
4. In Meta Messenger API settings:
   Callback URL: https://YOUR-DOMAIN/webhook
   Verify token: exactly the VERIFY_TOKEN you chose in .env
5. Subscribe the connected Page to the messages webhook field.
6. Test by messaging the Page using an account with an app role.
   Public access requires the appropriate pages_messaging approval/access.

Edit reply() in server.mjs to change the Thai answers.
This version uses keyword rules; it does not connect to an AI model.
Never put .env in public source control or send tokens in chat.

Production limits:
The server acknowledges before processing and keeps deduplication in memory.
Restarts can lose queued messages; send failures are logged without automatic retry.
Use a durable queue/store and bounded retries before relying on this for customer service.
The generic acknowledgement does not create or notify a human-agent ticket.

Official references:
https://developers.facebook.com/docs/messenger-platform/send-messages/
https://developers.facebook.com/docs/graph-api/webhooks/getting-started/
https://developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-pages
