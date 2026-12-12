# PDF logo memory reduction

The Wasmer screenshot reports an out-of-memory failure at `/request/8/pdf`.
The shared PDF header embedded the original 4000x4000 RGBA university logo
(2,168,226 bytes). Its uncompressed pixels alone occupy roughly 61 MiB, before
renderer copies, transparency handling, fonts, layout, and application state.
This is an identified source of avoidable memory use; no Wasmer heap profile
was collected, so it is not proof that the logo is the only cause.

The header now embeds a 240x240 PNG derived from that same artwork (70,418
bytes) at the existing 60x60 display size. The original artwork is preserved.
Regenerate with `php scripts/optimize-pdf-logo.php`. Service PDF cache keys are
updated together for requester/admin controllers and the generation job.

Local PHP 8.2 verification: all three PdfFormLogoTest cases passed, 21 assertions,
3.159 seconds, PHPUnit-reported memory 50 MB. Valid PDFs contained image objects
and the expected reduced logo. The service-request PDF was 72,115 bytes. The
original-logo baseline was stopped after roughly 90 seconds with only the first
case completed; it was not a completed comparative benchmark. No exact memory
reduction percentage is claimed.

The first service-request PDF page was rendered with pdftoppm and visually
checked. The logo and form layout remain visible. The existing Symbol-font
renderer warning remains; this change does not claim to fix all font/glyph issues.
Live Wasmer verification, records with long content/attachments, and the host's
peak memory limit remain outside this local check. Redeploy the latest commit
and retest the authenticated PDF route without changing authorization checks.
