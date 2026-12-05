# Arkemyst AI V5.0

1. Backup the currently working GitHub commit and existing legal pages before replacing anything. Prefer testing on a separate service/page first.
2. Upload app.py, knowledge.json, requirements.txt, .gitignore and optionally .env.example, test_app.py to the repository root in a single commit. Never upload real secrets.
3. Render Build Command: `pip install -r requirements.txt`
4. Render Start Command: `gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 4 app:app`
5. Preserve PAGE_ACCESS_TOKEN, VERIFY_TOKEN, APP_SECRET, GRAPH_API_VERSION from the functioning Render service. PAGE_ID is optional; use the actual page ID if necessary. Health check path: /health.
6. Preserve existing approved privacy, terms and deletion pages in legal/privacy.html, legal/terms.html, legal/data-deletion.html, or set PRIVACY_URL, TERMS_URL, DATA_DELETION_URL to existing external approved HTTPS pages. Do not deploy with these missing if Meta references these routes. Missing policies deliberately return HTTP 503 rather than fabricate policies.
7. Existing callback /webhook and subscriptions messages, messaging_postbacks remain. Verify real Messenger testing before release. Old postback payloads may reset to language selection.
8. Optional publicly accessible HTTPS image links: LOGO_URL, NIPT_IMAGE_URL, ALLERGY_IMAGE_URL, HPV_IMAGE_URL, DNA_IMAGE_URL. Without them the bot works with text and emoji only. Quick reply labels may be truncated by design; full FAQ questions appear in text.
9. Edit knowledge.json for all 7 languages. Review medical claims and translations before deployment. No pricing is included because public pricing and partner rates must be approved separately. Default WhatsApp is 66959535549, verify before publishing.
10. Local test: `pip install -r requirements.txt` then `python -m unittest -v test_app`. Test uses mocked API calls, not real Meta. Do not set GRAPH_API_VERSION to the test version in Render.

Limitations: This uses temporary in-memory processing and deduplication. A restart or send failure can lose an acknowledged message; production reliability requires a durable queue. No transcript database, automatic staff handoff, emergency triage or analytics. Contact menu provides WhatsApp link. Unrecognized free text returns language selection. No AI or translation API. Free Render cold starts remain. Existing legal text and logo images are not supplied. No actual deployment has been performed.
