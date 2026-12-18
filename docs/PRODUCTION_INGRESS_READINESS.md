# Restricted Linux ingress · K.5C

[NGINX template](../deploy/nginx.staging.conf.example) · [Generator and syntax validation](../deploy/k5c_ingress.py) · [Isolated boundary test](../deploy/k5c_mtls.py)

## Intended traffic path

Use an organization-managed private VPN or identity-aware TCP gateway with named users, enforced MFA, short-lived device credentials, access logs, revocation and a default-deny firewall. Only the authenticated gateway may forward raw TLS from private port 443 into the Linux network namespace on 127.0.0.1:8443. Preserve original SNI and Host. No public listener, direct container port, Windows tunnel, unauthenticated registration or management route is permitted. Require a separate MFA role and time-limited bastion access for infrastructure owners. No farmer account confers administration rights. Keep SSH, Docker, database, API, backup and dashboard inaccessible from client networks. Deny application egress. The forwarding service itself must be separately reviewed and tested.

The reserved name staging.invalid is deliberately unusable for external service. Bind a separately approved private name only after review. Install a verified server chain and key on read-only mounts, use a separate client trust root, short certificate lifetimes, revocation and renewal tests. Check expiry alarms and failed renewal. Keep HSTS pending hostname and recovery validation. The private listener enforces client certificates, TLS 1.2/1.3, host and SNI validation, security headers and no-store on dynamic routes. Only compiled public assets get immutable caching.

## Trust and CSRF

NGINX strips inbound forwarding, fixture and real-IP headers. The backend still rejects proxy-header trust and checks its own secure-cookie and origin settings. Only the approved HTTPS origin may be mapped to its fixed internal equivalent. All other origins fail. Mutation requests without Origin fail. Preserve the application X-KM-Farm header check and use the same browser origin for UI and API. Avoid installing this template on a shared namespace with untrusted processes. Any external service needs independent verification of preflight handling, site isolation, account recovery, certificate identity, retries, privacy terms and device logout.

The local template limits login by peer. A raw loopback forwarder can collapse all identities onto a single peer. Authenticate and rate-limit by principal at the outer boundary and test shared-peer behavior without relaxing the application limits. No client-supplied forwarding header is trusted. Keep the application's 20 overall / 19 per peer / 12 per identity per minute, two concurrent hash slots and single worker until shared controls exist.

## Actual tests and limitations

The initial reserved-IP example refused to bind on an isolated network. The final template binds loopback only. The packaged NGINX passed syntax with local keys and failed without client trust material. An additional offline test used distinct one-day private test certificates, a local resolver override inside a network-disabled container and an unmodified trust store. No host ports were bound. Registration returned 403, missing client certificate 400, admitted static page 200, private snapshot 404, invalid or missing origin 403 and the fifth rapid login 429. Four prior synthetically admitted logins reached an intentionally absent upstream and returned 502. This demonstrated boundary behavior only. The real application integration used the separate local NGINX path, including secure sessions, invalid host 421, oversized request 413, archive provenance, owner access, streaming cancellation and unbuffered responses.

No DNS, public trust, remote host, external MFA, working production credential recovery, externally reachable application or independent penetration assessment was established. Verify the combined architecture against the approved hostname and identity provider before granting even restricted access.

