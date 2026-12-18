# Local container TLS

The [runtime runner](../deploy/k5b_runtime.py) generated separate one-day self-signed IP SAN certificates for the two isolated projects with installed Git OpenSSL. Local HTTP requests redirected with status 308 to the exact loopback HTTPS URL. HTTPX verified the specific certificate. Edge used its public-key pin only in the test process. The operating system trust store and DNS were unchanged. The certificate has no public trust.

The 25-step test used a temporary private NGINX configuration derived from the image. Only the registration route differed. A random fixture header permitted synthetic registration while ordinary requests remained forbidden. Application origin, anti-CSRF header checks, authentication and rate limits remained active. The default gateway was then recreated without the override. The same fixture request was refused and a previously registered owner still authenticated, read the farm and saw the pending deletion request. Final HTTPS, rendering and asset checks passed.

Sessions had Secure, HttpOnly and SameSite=Strict. Password replacement invalidated the old cookie and prior password. Wrong Origin was refused. Two-owner isolation, account export, report download, private photo handling, logout and reauthentication passed. The test initially reached the 429 per-peer account limit. The repeat waited out the rate window. Additional negative tests refused an absent DSN and an absent serving package.

The tunnel closes when the test ends. Only an operator with local Docker privileges should reopen it. It binds IPv4 loopback exclusively and carries TLS to NGINX. There is no LAN, domain or public service. Keep the key files private and generate fresh local certificates for later rehearsals. A trusted deployment requires a separately approved hostname, certificate chain, access boundary and renewal test.

[Operator commands](CONTAINER_RUNTIME_VERIFICATION.md) · [NGINX](NGINX_RUNTIME_EVALUATION.md)

