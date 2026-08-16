# Linux installation and upgrade

## Supported baseline

- Debian 12 / Ubuntu 22.04+ or an RPM/systemd distribution with equivalent kernel features;
- Linux kernel 5.8+ and BTF for the optional CO-RE sensor;
- `auditd`, journald access, nftables, POSIX ACL tools, and CA certificates;
- packages verified by the distribution repository signature chain.

Install the signed Debian/RPM package, copy the issued mTLS certificate chain and Agent identity into `/var/lib/ntagentshield`, and edit `/etc/ntagentshield/agent.json`. Keep `privilege_separation.enabled=true`. Never run the Core as root or add `CAP_SYS_ADMIN` to work around an unsupported sensor.

Build source packages only in a trusted build environment with Go 1.23 or newer:

```text
cd agent
dpkg-buildpackage -us -uc -b
# or use the distribution RPM builder with packaging/rpm/ntagentshield-agent.spec
```

After verifying the package/repository signature, install with the distribution package manager (`apt install ./ntagentshield-agent_*.deb` or `dnf install ./ntagentshield-agent-*.rpm`). The package lifecycle creates the three non-login identities and required ACLs; do not replace them with root.

Run `ntagentshield-doctor --config /etc/ntagentshield/agent.json` before enabling services. Then use `systemctl enable --now ntagentshield-sensor.service ntagentshield-response.service ntagentshield-agent.service`. Sensor failure is visible in health and falls back only to configured auditd/journald collectors; it does not start a shell.

Package upgrades preserve the configuration and local policy. Verify the repository/package signature before upgrade, review configuration changes, run doctor, then restart helpers before Core. Uninstall stops/disables services and deliberately retains `/var/lib/ntagentshield` and `/var/lib/ntagentshield-response` for forensic recovery. Debian purge removes configuration but not forensic state.

The response trust root is pinned under `/var/lib/ntagentshield/trust`. That directory is setgid to `ntagentshield-ipc`: Core can create the public pin and the response helper can read it, but the response helper cannot replace it. Its private ledger/containment signing identity lives separately under `/var/lib/ntagentshield-response`.
