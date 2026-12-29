# blood-ntpserver

A small experimental NTPv3/v4 responder written in [Blood](https://blood-lang.org/).
The server listens on **127.0.0.1:8123** by default. You can change the port,
but the listener must stay on 127.0.0.1. It never changes the system clock.

By default, a missing or expired upstream sample produces leap indicator 3
and stratum 16. Clients should reject that time for synchronization. Use only
in an isolated lab. UDP is unauthenticated. There is no NTS support or
production clock discipline. See [clock behavior](docs/clock.md).

## Terminal dashboard and configuration

Use 1 for the overview, 2 for recent clients and 3 for request statistics.
P pauses the display while UDP continues. Q exits. Redirected output disables
the dashboard. There is no web interface.

Use --config PATH to load TOML. Explicit flags override environment variables,
which override TOML values and defaults. For example, --listen, NTP_LISTEN
and the listen key all accept 127.0.0.1:8124. Use --rate 2 --burst 5 to
limit each client to two requests per second with a five-request burst.
The default rate of zero disables limiting. Use --stratum only for local
clock experiments, never together with an upstream. Run --help for all flags.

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
