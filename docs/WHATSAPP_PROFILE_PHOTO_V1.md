# WhatsApp and Profile Photo V1

## WhatsApp
- Each card may store a separate WhatsApp number in international format (country code required).
- The public card displays a WhatsApp contact action only when a number is configured.
- The action redirects only to the generated official `https://wa.me/<digits>` destination; callers cannot supply a redirect target.
- Clicks are counted as the `whatsapp` native action and included in tenant analytics.

## Profile photo
- Card editors may upload JPG, PNG, or WEBP images up to 5 MiB and 4096 x 4096 pixels.
- Uploaded files are decoded and verified with Pillow; extensions and browser MIME types are not trusted.
- The public profile image endpoint resolves only published cards in active tenants.
- The workspace API returns a photo URL for preview/editing; the public serializer exposes a separate public photo URL.
- Uploaded files are stored with randomized filenames under a tenant/card-specific path.

## Preview hosting limitation
The current Render free preview uses the application's local filesystem. That filesystem is ephemeral and is not durable storage for customer uploads. A redeploy, restart, or instance replacement can remove uploaded profile photos. Therefore this implementation is suitable for feature validation on the preview only. Before real customer use, configure a persistent object-storage backend (for example an S3-compatible free-tier provider) and test backup, access control, and deletion behavior. No paid service or storage account is configured by this change.

## Privacy
Profile photos are public assets only for published cards. Draft, disabled, and inactive-tenant cards remain inaccessible through the public photo endpoint. Do not upload sensitive or private images to the temporary preview.
