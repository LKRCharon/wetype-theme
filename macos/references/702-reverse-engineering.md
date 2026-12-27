# WeType 3.0.4 (702)

Use the four SHA-256 values in `scripts/verify_official_wetype.sh` and verify
the Tencent signature before building. The official universal Settings App
binary, Flutter asset tree and connect icon matched the official 697 copy.
Reuse the [697 Settings map](697-reverse-engineering.md), including the six
Dart signed integers and adjacent c0 guards. All 11 named RGBA records and
their preceding 200 bytes matched at the same offsets despite a different
Assets.car hash. The SVG counts are 4, 10, 2, 2, 1 in palette order.

## Native thin-file offsets

| Role | arm64 | x86_64 |
| --- | --- | --- |
| V-menu | 0x11250c through 0x112518, step 4 | 0x125fef |
| Accent | — | 0x79d660 |
| Light voice literals | — | 0x1cdfde, 0x1ce4a6 |
| Voice literals | — | 0x1ce004, 0x1ce4cc, 0x1cf0c4, 0x1cf255 |
| Top red instruction | 0x74b35c | 0x80506b |
| Top green and blue doubles | 0x2efb060 | 0x2200708 |
| Bottom RGB doubles | 0x2eee290 | 0x21f4308 |

Compare the V-menu fragments, ordered literal occurrences, voice initializer
and double sequences independently. A single delta from 697 does not work.
Native patches were idempotent for all three themes on both architectures.
The signed macBlue candidate passed strict verification and Settings startup.
Dark Settings showed blue navigation, switches and the selected 1 微信 preview.
Verify live typing, selection and physical Control-Space separately after install.
