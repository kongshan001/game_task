# Local AD lab for AS-REP roast (a box you own)

Authorized testing only. Use a Samba AD DC or GOAD forest you already
run. Do not point this at anyone else's domain.

Create one user that does not require Kerberos preauth:

```bash
samba-tool user add asrepuser 'Passw0rd!'
samba-tool user show asrepuser
# set DONT_REQ_PREAUTH (0x400000) on that account, e.g.
samba-tool user edit asrepuser
```

Then, from an MCP client:

```
run_probe("ad.asrep_roast", target="<dc-ip>", candidate_endpoints=["asrepuser@CORP.LAB"])
```

or `test_active_directory(domain="CORP.LAB", target_ip="<dc-ip>", auth_profile=...)`
with a profile whose username is `asrepuser`.

The oracle re-requests the AS-REP and demands that `krbtgt` still require
preauth. A KDC that answers AS-REP for everyone earns nothing.
