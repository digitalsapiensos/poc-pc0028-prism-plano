# Vendor access for PC-0028 (scoping only)

Source: vendor pages read on 2026-12-07. This is documentation, not evidence: it only decides
which trial is reachable. Every matrix cell still needs a real run or stays «no probado».

| Vendor | Access route | Cost to test | What it means for PC-0028 |
|---|---|---|---|
| Port | Self-serve sign-up, Free plan, no card (port.io/pricing) | 0 € (Free: about 5 to 15 seats, 10k entities, 400 to 500 runs; sources disagree, check at sign-up) | Main trial. Needs a human sign-up with e-mail verification. |
| Cortex | Quote only, demo through sales (cortex.io/pricing) | Unknown until quoted | «no probado» unless a trial is granted. Asking sales means writing to a person, so it needs Higini's yes. |
| OpsLevel | Custom pricing (opslevel.com/pricing). Workflows, Automations and Agent Registry in preview, access through the account rep (docs.opslevel.com/docs/overview) | Unknown | «no probado» unless a trial plus preview access is granted. Same yes as Cortex. |

Free-plan run quota (400 to 500 runs) is far above what PC-0028 needs (about 10 runs),
so the controlled quota failure is simulated and labelled as such.

## Decision of 2026-12-07 (Venom L1 on behalf of Higini): no sales contact

Only a self-serve trial without a card counts. Checked on 2026-12-07:

- **OpsLevel: «no probado».** Primary source: the sign-in page (app.opslevel.com/users/sign_in) offers no
  sign-up, only «Don't have an account? Schedule a time to meet with our team.» Pricing is custom and the
  preview (Workflows, Automations, Agent Registry) is enabled by the account rep. Both routes are sales.
- **Cortex: «no probado».** Primary source: cortex.io/pricing is quote-only («Contact the team for a quote»).
  G2 states «Cortex does not offer a free trial». Some third-party sites mention a 14-day trial; the sign-up
  page (app.getcortexapp.com/signup) only renders with JavaScript and could not be checked from the factory,
  which also has no mailbox to verify a sign-up. vendors-hub has no Cortex or OpsLevel alias.
