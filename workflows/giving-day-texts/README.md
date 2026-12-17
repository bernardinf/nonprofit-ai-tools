# Giving-day texts

An n8n workflow that texts a nonprofit's supporters on a giving day (here, Giving Tuesday), from HubSpot through Twilio. It is built around consent: it texts only people who said yes, only at a decent hour, never twice, and it hears STOP.

*Status: a design you can import and adapt. It is not connected to any account, and it has not been run against a real Twilio number.*

## What it does, in five steps

1. **Check the number first.** Every 20 minutes on the day, it asks Twilio whether the toll-free number's verification is approved. If it is not, nothing is sent, and the team gets one email saying the day rests on the text-to-donate keyword instead. Carriers block texts from unapproved numbers, and approval can take weeks.
2. **Pick who is due a text.** It pulls the giving-day list from HubSpot and keeps only supporters with a recorded yes to texts, whose local time is between 10 a.m. and 7 p.m., and who are due the launch text or the last-call text. Each gets one of two fixed texts, with the nonprofit's name, a link on its own web domain and the STOP line. No AI writes them.
3. **Claim, then send.** Each supporter is marked in HubSpot as being texted before the text goes out, so a retry or a second run skips them. Texts go out three a second. Supporters with no usable mobile number go on a call list for the team.
4. **Log what happened.** Twilio reports each delivery to its own web address, and the workflow writes "delivered" or "failed" on the supporter's record. Delivery reports are kept apart from replies, so a report is never mistaken for a reply.
5. **Hear STOP and replies.** A STOP, or a plain "remove me", sets the supporter's text consent to no in HubSpot at once. Any other reply goes to a person.

## What it avoids

The usual way is one blast from the CRM. It fails in predictable ways: texts from a number carriers have not approved, STOP recorded in Twilio but not in the CRM (so the next campaign texts the person again), duplicate texts when a run repeats, and a donation page that fails on the day with no way to redirect the link. The research behind each of these, with sources, is in [`docs/research-notes/giving-day-texting.md`](../../docs/research-notes/giving-day-texting.md).

## Before you use it

- Replace `YOUR NONPROFIT`, `YOURDOMAIN.org` and the date in the step "Pick who is due now", and connect your HubSpot, Twilio and Gmail accounts in n8n.
- Have the two texts reviewed by a person, as they will read on a phone.
- The workflow follows United States rules (carrier registration, texting hours). In Canada, texting falls under Canada's anti-spam legislation (CASL), which has its own rules on consent and identification; check them for your organization before sending.
