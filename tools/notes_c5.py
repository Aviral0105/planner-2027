"""C5 · Computer networks."""
import notes_svg as d

A, P = "acc", "plain"

SVG = {
"map": lambda: d.cards("c5map", "C5 in one picture: how bytes get from your browser to a server and back", [
    ("Model", ["1 OSI vs TCP/IP"], A), ("Application", ["2 HTTP", "3 HTTP/1.1 → 2 → 3", "4 DNS", "8 WebSockets, SSE"], A),
    ("Transport + security", ["5 TCP vs UDP", "6 TLS / HTTPS"], A), ("Network", ["7 IP, subnets, NAT", "9 Type google.com"], A)]),
"layers": lambda: d.layers("osi", "Each layer wraps the one above: data → segment → packet → frame → bits", [
    ("7–5 Application", "HTTP, DNS, SMTP, TLS-ish · what apps speak · data", A),
    ("4 Transport", "TCP, UDP · ports, reliability, ordering · segment / datagram", P),
    ("3 Network", "IP, ICMP · addressing + routing across networks · packet", P),
    ("2 Data link", "Ethernet, Wi-Fi, ARP · MAC addresses, one hop · frame", P),
    ("1 Physical", "cables, radio, signals · bits", P)], lw=210,
    notes=["TCP/IP model merges OSI 5–7 into Application and 1–2 into Link: 4 layers. Routers work at layer 3, switches at 2."]),
"http": lambda: d.seq("httpx", "An HTTP request and response are just structured text over a connection", ["Browser", "Server"], [
    (0, 1, "GET /api/users/7 HTTP/1.1  · Host · Cookie · Accept"), (1, 1, "route → handler → DB"),
    (1, 0, "200 OK · Content-Type: application/json · Set-Cookie", "dash"), (0, 1, "POST /api/users  {name: 'Aviral'}"), (1, 0, "201 Created · Location: /api/users/8", "dash")]),
"versions": lambda: d.cards("hv", "HTTP/1.1 → HTTP/2 → HTTP/3: fixing head-of-line blocking layer by layer", [
    ("HTTP/1.1 (1997)", ["text protocol", "one request at a time", "per connection", "browsers open ~6", "connections per host"], P),
    ("HTTP/2 (2015)", ["binary frames", "many streams on one", "TCP connection", "header compression", "TCP loss still stalls all"], A),
    ("HTTP/3 (2022)", ["runs on QUIC over UDP", "streams independent", "(no TCP HOL blocking)", "TLS 1.3 built in", "faster setup, migration"], "good")]),
"dns": lambda: d.seq("dns", "Resolving www.google.com: the resolver walks root → TLD → authoritative, then caches", ["Browser/OS", "Resolver", "Root", "TLD .com", "google NS"], [
    (0, 0, "check browser + OS cache"), (0, 1, "www.google.com?"), (1, 2, "www.google.com?"), (2, 1, "ask .com servers", "dash"),
    (1, 3, "www.google.com?"), (3, 1, "ask ns1.google.com", "dash"), (1, 4, "www.google.com?"), (4, 1, "A 142.250.x.x (TTL 300)", "dash"),
    (1, 0, "142.250.x.x (now cached)", "dash")]),
"tcp": lambda: d.seq("tcp", "TCP: 3-way handshake to open, data with ACKs, 4-way close", ["Client", "Server"], [
    (0, 1, "SYN  seq = x"), (1, 0, "SYN-ACK  seq = y, ack = x + 1", "dash"), (0, 1, "ACK  ack = y + 1"), (0, 0, "connection ESTABLISHED"),
    (0, 1, "data (bytes x+1 …)"), (1, 0, "ACK (window = how much more I can take)", "dash"),
    (0, 1, "FIN"), (1, 0, "ACK", "dash"), (1, 0, "FIN", "dash"), (0, 1, "ACK → client waits in TIME_WAIT")]),
"cwnd": lambda: d.gantt("cw", "Congestion control: grow fast, back off on loss (TCP Reno style)", [
    ("Slow start", [(0, 4, "doubles: 1, 2, 4, 8, 16", A)]),
    ("Congestion avoid.", [(4, 8, "cwnd + 1 per RTT", P)]),
    ("Loss (3 dup ACKs)", [(8, 9, "halve", "bad")]),
    ("Fast recovery", [(9, 12, "linear again", P)])], 12, 1,
    ["Flow control (receiver window) protects the receiver; congestion control (cwnd) protects the network. Send rate = min(rwnd, cwnd). Time axis in round trips (RTT)."]),
"tls": lambda: d.seq("tls", "TLS 1.3 handshake: one round trip, then everything is encrypted", ["Client", "Server"], [
    (0, 1, "ClientHello: versions, ciphers, key share"), (1, 0, "ServerHello + key share", "dash"),
    (1, 0, "{Certificate, CertificateVerify, Finished} (encrypted)", "dash"), (0, 0, "verify cert chain → trusted CA, hostname"),
    (0, 1, "{Finished}"), (0, 1, "{GET / HTTP/1.1}  application data", "green")],
    ["Key exchange (ECDHE) agrees on a shared secret; certificates prove the server's identity; symmetric AES/ChaCha20 encrypts the data."]),
"nat": lambda: d.arch("nat", "NAT: many private devices share one public IP; the router rewrites ports", {
    "lan": (190, 150, 300, 220, "Home LAN 192.168.1.0/24", None, "zone"),
    "pc": (130, 110, 150, 44, "Laptop", "192.168.1.10:51000", P), "ph": (130, 200, 150, 44, "Phone", "192.168.1.11:51000", P),
    "r": (420, 150, 150, 72, "Router (NAT)", "public 49.36.x.x\nDHCP server", A), "srv": (650, 150, 150, 56, "Server", "142.250.x.x:443", P)},
    [("pc", "r", ""), ("ph", "r", ""), ("r", "srv", "49.36.x.x:40001 / :40002", "", (0, 54))], 290,
    ["NAT table: 40001 ↔ laptop:51000, 40002 ↔ phone:51000. Replies come back to the right device. Unsolicited inbound traffic has no entry → dropped."]),
"realtime": lambda: d.cards("rt", "Four ways to push updates to a browser", [
    ("Short polling", ["GET every n seconds", "simple, wasteful", "latency ≤ n s"], P),
    ("Long polling", ["server holds the request", "until data arrives", "then client re-asks"], P),
    ("Server-Sent Events", ["one HTTP response that", "stays open, server → client", "auto-reconnect, text only"], A),
    ("WebSocket", ["HTTP Upgrade → full duplex", "both sides send anytime", "chat, games, collab"], "good")]),
"google": lambda: d.flow("goo", "What happens when you type google.com and press Enter", [
    ("1 URL parse", "scheme https, host,\nHSTS list check", P), ("2 DNS", "cache → resolver →\nroot → .com → google", A), ("3 TCP", "SYN, SYN-ACK, ACK\nto port 443", P),
    ("4 TLS", "hello, cert check,\nkeys (1 RTT)", A), ("5 HTTP", "GET / with headers,\ncookies", P), ("6 Server side", "load balancer → web\nserver → services", P),
    ("7 Response", "200 + HTML (compressed,\nmaybe from a CDN)", P), ("8 Render", "parse HTML/CSS → DOM,\nfetch JS/CSS/images", A), ("9 Paint", "layout → paint →\ncomposite on screen", "good")], cols=3),
}

SECTIONS = [
("s1", "OSI vs TCP/IP layers", ["cC5-1"], r"""
Networking is split into **layers**, each using the one below and serving the one above. Each layer adds its own header (**encapsulation**).

[[svg:layers]]

### Concepts

| Device / thing | Layer | Uses |
| --- | --- | --- |
| Hub | 1 | Repeats bits to every port |
| Switch | 2 | Forwards frames by MAC address |
| Router | 3 | Forwards packets by IP address |
| Load balancer | 4 or 7 | L4: by IP/port. L7: by URL, headers, cookies |
| Firewall | 3–7 | Filters by IP/port or by content |

- **MAC address**: 48-bit hardware address, used within one local network. **ARP** maps IP → MAC on the LAN.
- **Port**: 16-bit number identifying a process on a host (443 HTTPS, 80 HTTP, 22 SSH, 53 DNS, 5432 Postgres).
- A connection is identified by the **5-tuple**: protocol, source IP, source port, dest IP, dest port.

### Why / trade-offs

- Layers let each piece evolve independently: HTTP doesn't care whether you're on Wi-Fi or fibre.
- The OSI model is for explaining; the Internet actually runs on the 4-layer TCP/IP model.

### Interview Q&A

??? Switch vs router?
A switch forwards frames inside one network using MAC addresses (layer 2); a router forwards packets between networks using IP addresses (layer 3).
???
??? What is encapsulation?
Each layer wraps the data from above in its own header: HTTP data → TCP segment → IP packet → Ethernet frame.
???
??? L4 vs L7 load balancer?
L4 routes on IP and port without reading the payload (fast). L7 understands HTTP, so it can route by path, header or cookie and terminate TLS.
???

### Traps

- Putting TLS at a single exact layer: it sits between transport and application (often called layer 6 in the OSI story).
- Saying MAC addresses are used across the Internet: they change at every hop.
"""),

("s2", "HTTP: methods, status codes, headers, cookies", ["cC5-2"], r"""
**HTTP** is a request–response protocol. Each request has a method, a path, headers and an optional body; each response has a status code, headers and a body.

[[svg:http]]

### Concepts

| Method | Meaning | Safe | Idempotent |
| --- | --- | --- | --- |
| GET | Read | yes | yes |
| POST | Create / action | no | no |
| PUT | Replace whole resource | no | yes |
| PATCH | Partial update | no | not guaranteed |
| DELETE | Remove | no | yes |
| HEAD / OPTIONS | Headers only / allowed methods (CORS preflight) | yes | yes |

| Status | Means | Common |
| --- | --- | --- |
| 1xx | Informational | 101 Switching Protocols (WebSocket) |
| 2xx | Success | 200 OK, 201 Created, 204 No Content |
| 3xx | Redirect | 301 permanent, 302/307 temporary, 304 Not Modified |
| 4xx | Client error | 400, 401 unauthenticated, 403 forbidden, 404, 409 conflict, 429 too many requests |
| 5xx | Server error | 500, 502 bad gateway, 503 unavailable, 504 gateway timeout |

- **Headers**: `Content-Type`, `Authorization: Bearer …`, `Cache-Control`, `ETag`/`If-None-Match`, `Accept-Encoding: gzip, br`.
- **Cookies**: server sends `Set-Cookie: sid=…; HttpOnly; Secure; SameSite=Lax`; the browser sends `Cookie` back automatically. `HttpOnly` hides it from JavaScript (XSS), `SameSite` limits cross-site sending (CSRF).
- HTTP is **stateless**: sessions are built with cookies or tokens.
- **CORS**: browsers block cross-origin responses unless the server allows them with `Access-Control-Allow-Origin`.

### Why / trade-offs

- Idempotency lets clients retry safely: retrying a PUT or DELETE is fine; retrying a POST may double-charge, so payment APIs use idempotency keys.
- 401 vs 403: 401 = "who are you?" (no/invalid credentials); 403 = "I know you, but no".

### Interview Q&A

??? PUT vs PATCH vs POST?
PUT replaces the resource at a known URL (idempotent). PATCH changes part of it. POST creates under a collection or triggers an action (not idempotent).
???
??? How does browser caching work with ETags?
The server sends `ETag: "v5"`; next time the browser sends `If-None-Match: "v5"`; if unchanged the server returns 304 with no body.
???
??? Session cookie vs JWT?
A session cookie holds an id looked up server-side (easy to revoke). A JWT is a signed self-contained token (no lookup, hard to revoke before expiry).
???

### Traps

- Saying 401 when you mean 403 (or the reverse).
- Using GET for actions that change data (crawlers and prefetchers will trigger them).
"""),

("s3", "HTTP/1.1 vs HTTP/2 vs HTTP/3", ["cC5-3"], r"""
Each version keeps HTTP's meaning (methods, headers, status codes) and changes how it travels over the wire.

[[svg:versions]]

### Concepts

- **Head-of-line (HOL) blocking**: a slow or lost item at the front blocks everything behind it.
- **HTTP/1.1**: keep-alive connections, but one request in flight per connection, so browsers open ~6 connections per host. Pipelining exists but is effectively unused.
- **HTTP/2**: binary framing, **multiplexed streams** over one TCP connection, **HPACK** header compression, stream priorities. Solves HOL at the HTTP layer, but one lost TCP packet still stalls every stream.
- **HTTP/3**: HTTP over **QUIC** (on UDP). Each stream is independently reliable, TLS 1.3 is built in (1-RTT, 0-RTT on resume), and connections survive IP changes (Wi-Fi → 4G) via connection IDs.

### Why / trade-offs

- HTTP/2 made bundling and domain sharding (HTTP/1.1 hacks) unnecessary.
- QUIC is in user space over UDP, so it can evolve quickly, but some networks throttle UDP and it uses more CPU.

### Interview Q&A

??? What problem does HTTP/2 solve and what does it not?
It removes HTTP-level HOL blocking by multiplexing streams on one connection, but TCP-level HOL blocking remains on packet loss.
???
??? Why is HTTP/3 built on UDP?
To get stream-level reliability without TCP's in-order delivery for the whole connection, and to ship a new transport without OS kernel changes.
???

### Traps

- Saying HTTP/2 requires a new API style: the semantics are identical.
- Saying UDP makes HTTP/3 unreliable: QUIC adds its own reliability.
"""),

("s4", "DNS resolution + caching", ["cC5-4"], r"""
**DNS** turns names (`www.google.com`) into IP addresses. It is a distributed, hierarchical, heavily cached database.

[[svg:dns]]

### Concepts

- **Recursive resolver** (ISP, 8.8.8.8, 1.1.1.1) does the work; **root**, **TLD** and **authoritative** servers each answer "ask them next" or the final answer.
- **Records**: `A` (IPv4), `AAAA` (IPv6), `CNAME` (alias), `MX` (mail), `NS` (name servers), `TXT` (verification, SPF), `SRV`.
- **TTL** says how long to cache an answer. Caches: browser → OS → resolver.
- DNS mostly uses **UDP port 53** (TCP for large responses and zone transfers); DoH/DoT encrypt it.
- **GeoDNS / latency-based DNS** returns different IPs per region (how CDNs send you to a nearby server).

```bash
dig www.google.com +short          # final answer
dig www.google.com +trace          # watch root → .com → google.com
```

### Why / trade-offs

- Caching keeps DNS fast and the roots unloaded; the price is slow propagation. Lower the TTL before a migration.
- DNS-based load balancing is coarse: clients cache answers, so failover takes up to a TTL.

### Interview Q&A

??? Recursive vs iterative resolution?
The client asks the resolver once (recursive); the resolver asks root, TLD and authoritative servers one after another (iterative).
???
??? A vs CNAME record?
A maps a name to an IPv4 address. CNAME maps a name to another name, which is then resolved.
???
??? Why did my DNS change take hours to show up?
Resolvers and clients cached the old answer for its TTL.
???

### Traps

- Saying the browser asks the root server directly.
- Forgetting the TTL when planning a cutover.
"""),

("s5", "TCP vs UDP, handshake, flow + congestion control", ["cC5-5"], r"""
**TCP** gives a reliable, ordered byte stream. **UDP** sends independent datagrams with no guarantees. Most interview questions are about how TCP earns its guarantees.

[[svg:tcp]]

### Concepts

| | TCP | UDP |
| --- | --- | --- |
| Connection | Yes (handshake) | No |
| Reliability | ACKs + retransmission | None |
| Ordering | Sequence numbers | None |
| Flow / congestion control | Yes | No |
| Header | 20+ bytes | 8 bytes |
| Used by | HTTP/1–2, databases, SSH | DNS, video calls, games, QUIC |

- **Sequence numbers** count bytes; **ACKs** say "I have everything up to n".
- **Retransmission** after a timeout or 3 duplicate ACKs (fast retransmit).
- **Flow control**: the receiver advertises a window (`rwnd`) of free buffer space.
- **Congestion control**: the sender keeps `cwnd` to avoid overloading the network.
- **TIME_WAIT**: the closing side waits ~2×MSL so late packets don't confuse a new connection on the same ports.

[[svg:cwnd]]

### Why / trade-offs

- TCP's reliability adds latency (handshake, waiting for retransmits). For live video, a late packet is useless, so UDP wins.
- Nagle's algorithm batches small writes; interactive apps disable it (`TCP_NODELAY`).

### Interview Q&A

??? Why a 3-way handshake and not 2?
Both sides must confirm the other received their initial sequence number; it also stops stale duplicate SYNs from opening connections.
???
??? Flow control vs congestion control?
Flow control stops the sender overwhelming the receiver (rwnd). Congestion control stops it overwhelming the network (cwnd).
???
??? When would you choose UDP?
When low latency matters more than every packet arriving (voice, games, live video, DNS) or when you build your own reliability (QUIC).
???

### Traps

- Saying TCP guarantees delivery: it guarantees ordered delivery or a reported failure.
- Mixing up which side ends in TIME_WAIT (the one that closes first).
"""),

("s6", "TLS / HTTPS handshake", ["cC5-6"], r"""
**TLS** gives a connection **confidentiality** (encryption), **integrity** (tamper detection) and **authentication** (you're talking to the real server). HTTPS = HTTP over TLS.

[[svg:tls]]

### Concepts

- **Asymmetric crypto** (ECDHE key exchange, RSA/ECDSA signatures) is used only during the handshake; **symmetric** (AES-GCM, ChaCha20) encrypts the data because it is far faster.
- **Certificate**: the server's public key + domain names, signed by a **Certificate Authority**. The browser checks the chain up to a trusted root, the hostname, and expiry.
- **Forward secrecy**: ephemeral keys mean stealing the server's private key later can't decrypt past traffic.
- TLS 1.3: 1-RTT handshake, 0-RTT resumption (replay risk), removed weak ciphers.
- **mTLS**: the client also presents a certificate (service-to-service auth).
- **TLS termination**: often at the load balancer, with plain HTTP or new TLS inside the data centre.

### Why / trade-offs

- HTTPS costs one extra round trip per new connection (TLS 1.3) and a little CPU; connection reuse and HTTP/2 make it negligible.
- Terminating TLS at the load balancer simplifies certificates but means internal traffic must be protected another way.

### Interview Q&A

??? Why not use asymmetric encryption for all data?
It is orders of magnitude slower; it is used to agree on a symmetric key, which then encrypts the data.
???
??? How does the browser know the certificate is genuine?
It verifies the CA's signature chain up to a root in its trust store, checks the hostname matches and the certificate hasn't expired or been revoked.
???
??? What does HTTPS not protect?
The destination IP and (without ECH) the hostname in SNI are visible; it also doesn't protect against a compromised server.
???

### Traps

- Saying TLS "encrypts with the server's public key": modern TLS derives a shared key with ECDHE.
- Forgetting the hostname check (a valid cert for another domain is still a failure).
"""),

("s7", "IP addressing, subnetting, NAT, DHCP", ["cC5-7"], r"""
An **IPv4 address** is 32 bits written as four bytes (`192.168.1.10`). A **subnet** groups addresses that share a prefix; routers forward by the longest matching prefix.

[[svg:nat]]

### Concepts

- **CIDR**: `192.168.1.0/24` = first 24 bits are the network, 8 bits for hosts → 256 addresses, 254 usable (network and broadcast addresses reserved).
- **Usable hosts** = 2^(32 − prefix) − 2. `/26` → 62, `/28` → 14, `/30` → 2.
- **Private ranges**: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`. Not routable on the Internet.
- **NAT**: the router rewrites private source IP:port to its public IP:new port and remembers the mapping.
- **DHCP**: a new device broadcasts Discover → Offer → Request → Ack and gets an IP, subnet mask, gateway and DNS server.
- **IPv6**: 128-bit addresses, no NAT needed, written `2001:db8::1`.
- In the cloud, a **VPC** is your private network split into subnets (public subnets route to an Internet gateway, private subnets go out via a NAT gateway).

```text
Split 10.0.0.0/24 into 4 equal subnets → borrow 2 bits → /26 (64 addresses each)
10.0.0.0/26    hosts .1  – .62
10.0.0.64/26   hosts .65 – .126
10.0.0.128/26  hosts .129 – .190
10.0.0.192/26  hosts .193 – .254
```

### Why / trade-offs

- NAT saved IPv4 from running out, but breaks end-to-end reachability (why P2P apps need STUN/TURN).
- Bigger subnets are simpler; smaller ones isolate tiers (web, app, DB) with tighter firewall rules.

### Interview Q&A

??? How many usable hosts in a /27?
2^5 − 2 = 30.
???
??? How does a home router let several devices share one public IP?
NAT: it rewrites each outgoing connection's source to its public IP and a unique port, and maps replies back using that table.
???
??? What does DHCP give a device?
An IP address (leased), subnet mask, default gateway and DNS servers.
???

### Traps

- Forgetting to subtract network and broadcast addresses.
- Saying private IPs are "secure": NAT is not a firewall policy, it just has no mapping for unsolicited traffic.
"""),

("s8", "WebSockets, polling, server-sent events", ["cC5-8"], r"""
HTTP is client-initiated. To push updates from server to client you can poll, hold requests open, stream events, or upgrade to a **WebSocket**.

[[svg:realtime]]

### Concepts

- **WebSocket**: starts as `GET` with `Upgrade: websocket`; the server answers **101 Switching Protocols**, then both sides exchange frames over the same TCP connection.
- **SSE**: `Content-Type: text/event-stream`, server writes `data: ...\n\n` lines; the browser's `EventSource` reconnects automatically. One-way.
- Scaling WebSockets: each connection is long-lived and sticky to one server, so you need a pub/sub layer (Redis, Kafka) to fan messages out across servers (H3: chat design).

```javascript
// Browser
const ws = new WebSocket("wss://chat.example.com/room/42");
ws.onmessage = (e) => render(JSON.parse(e.data));
ws.send(JSON.stringify({ text: "hi" }));

const es = new EventSource("/scores/stream");      // SSE
es.onmessage = (e) => updateScore(e.data);
```

### Why / trade-offs

| Need | Pick |
| --- | --- |
| Occasional updates, simplest code | Short polling |
| Server → client only (notifications, live scores, LLM token streaming) | SSE |
| Two-way, low latency (chat, multiplayer, collaborative editing) | WebSocket |
| Clients behind strict proxies | Long polling as a fallback |

### Interview Q&A

??? How does a WebSocket connection start?
With an HTTP/1.1 Upgrade request; after the 101 response, the TCP connection carries WebSocket frames in both directions.
???
??? SSE vs WebSocket?
SSE is one-way over plain HTTP with built-in reconnect; WebSocket is full-duplex with its own framing. Use SSE when only the server sends.
???
??? How do you scale WebSockets to millions of users?
Many gateway servers holding connections, a connection registry (user → server), and pub/sub to route messages to the right gateway.
???

### Traps

- Using WebSockets for everything, including plain request/response APIs.
- Forgetting heartbeats/pings: idle connections get killed by proxies.
"""),

("s9", "What happens when you type google.com", ["cC5-9"], r"""
The classic question ties the whole topic together. Answer it as a sequence and go one level deeper wherever the interviewer nods.

[[svg:google]]

### Model answer (say it in about 2 minutes)

1. **Parse**: the browser sees no scheme, checks its HSTS list, and uses `https://www.google.com`.
2. **DNS**: browser cache → OS cache → resolver; on a miss the resolver asks root → `.com` → Google's name servers and returns an IP (often a nearby edge thanks to GeoDNS/anycast).
3. **TCP**: 3-way handshake with that IP on port 443 (or QUIC over UDP for HTTP/3).
4. **TLS 1.3**: key exchange, certificate verification against trusted CAs, then encrypted traffic.
5. **HTTP request**: `GET /` with headers (cookies, accept-encoding, user-agent).
6. **Server side**: anycast edge → load balancer (TLS may terminate here) → front-end servers → backend services, caches, databases.
7. **Response**: 200 with compressed HTML; static assets often come from a CDN.
8. **Rendering**: HTML → DOM, CSS → CSSOM, JavaScript runs; more requests for CSS/JS/images (multiplexed over HTTP/2/3).
9. **Paint**: layout → paint → composite. Connection kept alive for further requests.

### Interview Q&A

??? Where can this be slow, and how do you speed it up?
DNS (caching, prefetch), connection setup (keep-alive, HTTP/2–3, TLS 1.3, CDN edges close to users), server time (caching), payload (compression, smaller JS), rendering (critical CSS, lazy-load images).
???
??? What changes if the site uses a CDN?
DNS returns a nearby edge server; TLS and cached content are served from the edge; only misses go to the origin.
???

### Traps

- Skipping TLS or DNS caching.
- Going too deep on one step before giving the whole picture.
"""),
]

SHORT = {
"s1": ["OSI 7 for explaining, TCP/IP 4 in practice.", "Switch = L2 (MAC), router = L3 (IP), L7 LB reads HTTP.", "Encapsulation: data → segment → packet → frame.", "Connection = 5-tuple (proto, src IP:port, dst IP:port)."],
"s2": ["GET/PUT/DELETE idempotent; POST not (use idempotency keys).", "401 = not authenticated, 403 = not allowed.", "ETag + If-None-Match → 304.", "Cookie flags: HttpOnly (XSS), Secure, SameSite (CSRF).", "HTTP is stateless; sessions via cookies/tokens."],
"s3": ["1.1: one request per connection at a time (~6 connections).", "2: multiplexed streams on one TCP; TCP loss still blocks all.", "3: QUIC over UDP, independent streams, TLS 1.3 built in, connection migration."],
"s4": ["Resolver walks root → TLD → authoritative; everyone caches by TTL.", "A = IPv4, AAAA = IPv6, CNAME = alias, MX = mail, NS = name servers.", "DNS = UDP 53 mostly.", "Lower TTL before migrations."],
"s5": ["TCP: reliable ordered stream. UDP: fire and forget, 8-byte header.", "SYN → SYN-ACK → ACK. FIN/ACK ×2 to close; closer sits in TIME_WAIT.", "Flow control = rwnd (receiver). Congestion = cwnd (network).", "Slow start doubles, then +1 per RTT, halve on loss."],
"s6": ["TLS = confidentiality + integrity + authentication.", "Asymmetric only for handshake (ECDHE); symmetric AES for data.", "Cert chain → trusted CA + hostname + expiry.", "TLS 1.3 = 1 RTT; forward secrecy via ephemeral keys."],
"s7": ["Usable hosts = 2^(32 − prefix) − 2. /24 → 254, /26 → 62, /27 → 30.", "Private: 10/8, 172.16/12, 192.168/16.", "NAT rewrites src IP:port, keeps a mapping table.", "DHCP: Discover, Offer, Request, Ack."],
"s8": ["Short poll < long poll < SSE (server → client) < WebSocket (both ways).", "WebSocket = HTTP Upgrade → 101 → frames.", "Scale WebSockets with pub/sub + connection registry.", "Send heartbeats."],
"s9": ["URL → DNS → TCP → TLS → HTTP → LB → servers → response → render → paint.", "Give the full chain first, then go deep where asked.", "Speedups: caching, CDN, HTTP/2–3, compression, keep-alive."],
}

QUIZ = [
("A router forwards traffic using…", ["MAC addresses", "IP addresses", "Port numbers only"], 1, "Routers are layer 3."),
("Which method is NOT idempotent?", ["PUT", "DELETE", "POST"], 2, "Two POSTs can create two resources."),
("A logged-in user requests an admin page they can't access. Correct status?", ["401", "403", "404"], 1, "Authenticated but not allowed."),
("What does HTTP/2 NOT fix?", ["Many requests per connection", "Header size", "TCP head-of-line blocking"], 2, "One lost TCP packet still stalls every stream."),
("HTTP/3 runs on…", ["TCP", "QUIC over UDP", "SCTP"], 1, "QUIC provides reliability per stream."),
("Which record maps a name to another name?", ["A", "CNAME", "MX"], 1, "CNAME = canonical name alias."),
("Why do DNS changes take time to appear?", ["Root servers are slow", "Answers are cached until their TTL expires", "DNS uses TCP"], 1, "TTL-based caching."),
("Purpose of TCP's receive window?", ["Avoid network congestion", "Avoid overwhelming the receiver", "Encrypt data"], 1, "That's flow control."),
("After a loss detected by 3 duplicate ACKs, TCP Reno…", ["Resets cwnd to 1", "Halves cwnd", "Doubles cwnd"], 1, "Fast recovery halves it (a timeout resets to 1)."),
("In TLS, the bulk data is encrypted with…", ["The server's RSA public key", "A symmetric key agreed in the handshake", "The CA's key"], 1, "Symmetric ciphers are much faster."),
("How many round trips does a fresh TLS 1.3 handshake add?", ["1", "2", "3"], 0, "TLS 1.3 is 1-RTT."),
("Usable hosts in 10.0.0.0/28?", ["14", "16", "30"], 0, "2^4 − 2."),
("Which address is private?", ["8.8.8.8", "172.20.4.1", "142.250.1.1"], 1, "172.16.0.0/12 is private."),
("Live cricket scores pushed to browsers, nothing sent back. Best fit?", ["WebSocket", "Server-Sent Events", "Short polling every 100 ms"], 1, "One-way streaming over HTTP with auto-reconnect."),
("A WebSocket connection begins with…", ["A UDP packet", "An HTTP Upgrade request answered by 101", "A DNS TXT lookup"], 1, "Then frames flow both ways."),
]

HANDS = [
("Watch a request", "Open DevTools → Network on any site; for one request note the protocol (h2/h3), status, timing breakdown (DNS, connect, SSL, TTFB) and caching headers.", "20 min"),
("dig + curl", "Run `dig +trace google.com`, `curl -v https://example.com`, and `curl -I` with and without an If-None-Match header to get a 304.", "30 min"),
("Wireshark the handshake", "Capture a page load; find the TCP SYN/SYN-ACK/ACK and the TLS ClientHello/ServerHello. Screenshot them into your notes.", "45 min"),
("Subnetting drill", "Split 10.0.0.0/16 into a /24 public, a /24 private and a /26 database subnet; list ranges and usable hosts.", "20 min"),
("TCP vs UDP echo", "Write a Python TCP echo server and a UDP echo server with clients; send 1,000 messages and count what arrives with UDP.", "40 min"),
("Live updates", "Build a tiny FastAPI app with an SSE endpoint and a WebSocket chat endpoint; open two browser tabs and chat.", "60 min"),
]

READ = [
("High Performance Browser Networking (free online)", "https://hpbn.co/", "3, 5, 6, 8", "TCP, TLS, HTTP/2, WebSocket chapters"),
("MDN: An overview of HTTP", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview", "2", "Whole page"),
("MDN: HTTP response status codes", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Status", "2", "Skim the list"),
("Cloudflare: What is DNS?", "https://www.cloudflare.com/learning/dns/what-is-dns/", "4", "Whole article"),
("Cloudflare: What happens in a TLS handshake?", "https://www.cloudflare.com/learning/ssl/what-happens-in-a-tls-handshake/", "6", "Whole article"),
("Cloudflare: What is HTTP/3?", "https://www.cloudflare.com/learning/performance/what-is-http3/", "3", "Whole article"),
("MDN: WebSockets API", "https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API", "8", "Overview"),
("Computer Networking: A Top-Down Approach (Kurose & Ross)", "https://gaia.cs.umass.edu/kurose_ross/index.php", "all", "Optional textbook and free lectures"),
]

TOPIC = {"id": "C5", "title": "Computer networks", "sec": "C5", "map": "map", "quizItem": "cC5-10",
         "intro": "About 10 h. Focus on what backend and system-design interviews ask: HTTP, DNS, TCP/UDP, TLS, and real-time push. Finish with the 'type google.com' answer, which ties it all together. Pass mark: 12/15.",
         "handsIntro": "Keep a <code>c5-networks</code> folder with screenshots (DevTools, Wireshark) and small Python/FastAPI experiments.",
         "extra": "High Performance Browser Networking (Ilya Grigorik) is free online and the best single read here."}
