# QR, vCard and NFC handoff

## QR Code
Published cards expose an SVG QR code at:
`/api/public/cards/<card-slug>/qr/`

The QR payload is the absolute HTTPS public card URL with the source label `?src=qr` (for example, `/c/<card-slug>/?src=qr`) built from the incoming request host. Opening the card records a QR-attributed view. Only published cards in active tenants are available. The endpoint uses the existing public-card throttle scope.

## vCard
Published cards expose a downloadable vCard 3.0 file at:
`/api/public/cards/<card-slug>/vcard/`

The file contains the public display name and available job title, company, phone, email, website, location note, and public profile URL. Keep sensitive/private contact details out of a published profile.

## NFC writing procedure
The platform generates the destination URL; writing a physical NFC tag is performed by a phone with NFC capability and a writable NFC tag.

1. Publish the card and open its public URL over HTTPS.
2. Copy the public HTTPS URL and append `?src=nfc` (for example, `/c/<card-slug>/?src=nfc`). Do not copy an API URL or the QR image URL.
3. Use a reputable NFC tag-writing app on an NFC-capable phone and choose a URL/URI NDEF record.
4. Write the HTTPS public URL to a compatible writable NFC tag.
5. Test the tag on a second phone with NFC enabled, screen unlocked, and supported NFC reading.
6. Confirm it opens the correct public card. Test again after editing the profile and after disabling/unpublishing the card.

Prefer storing only the source-labelled URL on the tag, not a static contact payload. This lets the analytics dashboard distinguish NFC visits from QR and direct visits. This keeps the NFC destination current when the owner updates the online card and allows disabled/unpublished cards to stop being served.

## Physical test status
A physical NFC tag and two NFC-capable phones are required for an actual read/write test. CI can verify URL generation and QR/vCard responses, but cannot certify NFC hardware compatibility or real-world tap behavior.
