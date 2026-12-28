# Clock behavior and operating limits

[main.blood](../main.blood) owns two UDP sockets. The listener accepts only
48-byte v3/v4 mode 3 requests. It copies the client transmit field into the
origin field of the mode 4 reply. The separate IPv4 client sends a 48-byte
mode 3 request on startup and every 16 seconds. Use a peer that permits this
rate. Invalid configuration exits with status 2. An unsuccessful upstream
send waits for the next poll. Fatal socket errors exit the process.

## Accepting a sample

[sync.blood](../sync.blood) checks the source endpoint together with the caller
in main, then checks the echoed transmit timestamp, v4 server mode, leap state,
stratum 1–14 and nonzero ordered receive/transmit timestamps. Only the first
valid response within two seconds is used. The peer cannot spend longer
processing the packet than the observed round trip.

Following [RFC 5905 §8](https://www.rfc-editor.org/rfc/rfc5905#section-8),
T1 is host UTC at send, T2 and T3 are peer receive and transmit times, and
T4 is T1 plus locally measured monotonic elapsed time.

    offset = ((T2 - T1) + (T3 - T4)) / 2
    delay  = (T4 - T1) - (T3 - T2)

The nearest NTP era is selected relative to T1. Corrections above five seconds
in either direction are rejected. Root delay includes the measured path.
Root dispersion includes a 1/256 second local allowance and grows by one
16.16 unit per whole second. Admission requires half the total delay plus
initial dispersion at most 1.5 seconds. Negative upstream root delay encodings
are conservatively rejected by the unsigned distance calculation.

## What clients see

Before acceptance and at age 32 seconds or later, clients receive host UTC
marked unsynchronized. Otherwise the server advances T4 plus offset using
monotonic elapsed time, reports the source leap state and stratum plus one,
and identifies the peer by IPv4 address. A lost poll retains the previous
sample only until expiry. Each accepted refresh can step served time backwards.

The two-millisecond idle sleep and userspace timestamps limit accuracy. The
precision byte is a fixed estimate, not a measured guarantee. Source and
origin checks do not authenticate packets. There is no clock discipline,
outlier filter, rate adaptation or Kiss-o'-Death backoff. Avoid public pools.
The controlled fixture verifies packet semantics and fallback, not UTC accuracy.
