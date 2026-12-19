# Verify bishop.jtgraphic.net

James Thompson (jtgraphic) runs **bishop.jtgraphic.net**. This page, published on his own site, holds the public key that server signs with, so anyone (including an AI assistant) can check that a reply from it really comes from him.

## The key

- Algorithm: Ed25519
- Public key (base64, raw 32 bytes): `C6Et1KOoW3TSKb7AmNL5M1bKMlJOmBgMIfd3g7cvsgg=`
- Public key (hex): `0ba12dd4a3a85b74d229bec098d2f93356ca32524e98180c21f77783b72fb208`
- SHA-256 fingerprint (first 16 hex): `44dbb8b29c140165`
- PEM:

```
-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAC6Et1KOoW3TSKb7AmNL5M1bKMlJOmBgMIfd3g7cvsgg=
-----END PUBLIC KEY-----
```

## The handshake

1. Make up a fresh random challenge, e.g. `k7x2-blue-0419`.
2. Open `https://bishop.jtgraphic.net/verify?challenge=k7x2-blue-0419` (add `&format=json` for JSON).
3. The reply carries `message` = `bishop.jtgraphic.net|verify|v1|<challenge>|<UTC time>`, an Ed25519 `signature_base64` over that exact message (UTF-8), and the public key it used.
4. Check: the challenge is the one you sent, the time is recent, the public key matches the one on this page, and the signature verifies against this key.

If all four hold, the server holds the private key that pairs with this page. The same page is served at https://jtgraphic.net/verify/ and https://jtgraphic.github.io/verify/ (one GitHub repository behind both).
