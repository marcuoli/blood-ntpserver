# Security policy

This server targets the pre-alpha Blood language. It is experimental.
There is no production security guarantee or supported release branch yet.

Report suspected vulnerabilities through the private **Report a vulnerability**
form on this repository's Security tab. Include the affected commit, Blood
version, OS, architecture and minimal steps with synthetic inputs. Never put
credentials, raw production logs or personal data into issues or pull requests.

Use only verified compiler downloads. Before adopting a compiler update,
review the official release notes, API changes and relevant security notices.
Run the package tests on the new compiler before replacing a known-good pin.

Keep the listener on loopback. The optional upstream uses unauthenticated
UDP. Only select a trusted lab peer that permits the polling interval.
Do not use this server to discipline production clocks or expose it to
the internet. Never supply secrets in command-line arguments.
