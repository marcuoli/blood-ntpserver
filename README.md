# blood-ntpserver

A small experimental NTPv3/v4 responder written in [Blood](https://blood-lang.org/).
It listens on **127.0.0.1:8123**. It can follow one trusted NTPv4 peer and
only adjusts the time it serves. It never changes the system clock.

With no peer or an expired sample, the server returns host UTC with leap
indicator 3 and stratum 16. Clients should reject that time for synchronization.
Use only in an isolated lab. No authentication, rate adaptation, public listener,
NTS or production clock discipline. See [clock behavior](docs/clock.md).

## Build on Linux

Use [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26)
and Clang 18. Blood is pre-alpha. Verify the compiler checksums and read
the release notes before changing versions. Install Git and CA certificates.

    git clone https://github.com/marcuoli/blood-ntpserver.git
    cd blood-ntpserver
    blood pkg fetch
    blood check
    blood lint
    blood test --engine vm
    blood test
    mkdir -p ../out
    blood build ntp.main --release -o "$PWD/../out/ntp"

## Run and test

    ../out/ntp --version
    NO_COLOR=1 NTP_LANGUAGE=pt-BR ../out/ntp --help
    ../out/ntp

Stop with Ctrl+C. The source build reports 0.0.0+unknown. Supported languages
are en, es and pt-BR. To poll a trusted IPv4 lab peer every 16 seconds, supply
its address and port. This example assumes a separate local NTP service.

    NTP_UPSTREAM=127.0.0.1:123 ../out/ntp

With UDP 8123 free, run both checks using Python 3 with assertions enabled.
Each starts and stops its own process. The second takes about 49 seconds.

    unset NTP_UPSTREAM
    python3 smoke.py ../out/ntp
    python3 upstream_test.py ../out/ntp

See [SECURITY.md](SECURITY.md) for confidential reporting. Licensed under
the [Universal Permissive License 1.0](LICENSE).
