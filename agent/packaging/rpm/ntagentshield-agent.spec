Name:           ntagentshield-agent
Version:        %{?version}%{!?version:0.1.0}
Release:        1%{?dist}
Summary:        Linux-first endpoint EDR sensor and typed response agent
License:        Apache-2.0
URL:            https://github.com/paddman/NTAgentShieldLinux
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz
BuildRequires:  golang >= 1.23
BuildRequires:  make
BuildRequires:  systemd-rpm-macros
Requires:       systemd, nftables, audit, acl, ca-certificates

%description
Unprivileged NTAgentShield Core Agent with restricted eBPF telemetry and signed
typed-response helpers. No Central Console or generic shell is included.

%prep
%autosetup -n NTAgentShieldLinux-%{version}

%build
make -C agent build

%install
install -D -m 0755 agent/bin/ntagentshield-agent %{buildroot}%{_bindir}/ntagentshield-agent
install -D -m 0755 agent/bin/ntagentshield-sensor %{buildroot}%{_bindir}/ntagentshield-sensor
install -D -m 0755 agent/bin/ntagentshield-response %{buildroot}%{_bindir}/ntagentshield-response
install -D -m 0755 agent/bin/ntagentshield-doctor %{buildroot}%{_bindir}/ntagentshield-doctor
install -D -m 0644 agent/packaging/systemd/ntagentshield-agent.service %{buildroot}%{_unitdir}/ntagentshield-agent.service
install -D -m 0644 agent/packaging/systemd/ntagentshield-sensor.service %{buildroot}%{_unitdir}/ntagentshield-sensor.service
install -D -m 0644 agent/packaging/systemd/ntagentshield-response.service %{buildroot}%{_unitdir}/ntagentshield-response.service
install -D -m 0644 agent/packaging/systemd/ntagentshield-tracefs.service %{buildroot}%{_unitdir}/ntagentshield-tracefs.service
install -D -m 0640 agent/config/linux.example.json %{buildroot}%{_sysconfdir}/ntagentshield/agent.json
install -D -m 0640 agent/policies/default-policy.json %{buildroot}%{_sysconfdir}/ntagentshield/policies/default-policy.json

%pre
getent group ntagentshield-ipc >/dev/null || groupadd -r ntagentshield-ipc
for account in ntagentshield-agent ntagentshield-sensor ntagentshield-response; do
    getent group "$account" >/dev/null || groupadd -r "$account"
    getent passwd "$account" >/dev/null || useradd -r -M -g "$account" -s /sbin/nologin "$account"
done
usermod -a -G ntagentshield-ipc ntagentshield-agent

%post
install -d -o ntagentshield-agent -g ntagentshield-agent -m 0700 /var/lib/ntagentshield
setfacl -m u:ntagentshield-response:--x /var/lib/ntagentshield
install -d -o ntagentshield-agent -g ntagentshield-ipc -m 2750 /var/lib/ntagentshield/trust
install -d -o ntagentshield-response -g ntagentshield-response -m 0700 /var/lib/ntagentshield-response
chown root:ntagentshield-ipc %{_sysconfdir}/ntagentshield
chmod 0750 %{_sysconfdir}/ntagentshield
chmod 0640 %{_sysconfdir}/ntagentshield/agent.json %{_sysconfdir}/ntagentshield/policies/default-policy.json
setfacl -m u:ntagentshield-agent:r %{_sysconfdir}/ntagentshield/agent.json %{_sysconfdir}/ntagentshield/policies/default-policy.json
setfacl -m u:ntagentshield-sensor:r %{_sysconfdir}/ntagentshield/agent.json
setfacl -m u:ntagentshield-response:r %{_sysconfdir}/ntagentshield/agent.json %{_sysconfdir}/ntagentshield/policies/default-policy.json
%systemd_post ntagentshield-sensor.service ntagentshield-response.service ntagentshield-agent.service

%preun
%systemd_preun ntagentshield-agent.service ntagentshield-sensor.service ntagentshield-response.service

%postun
%systemd_postun_with_restart ntagentshield-sensor.service ntagentshield-response.service ntagentshield-agent.service

%files
%config(noreplace) %{_sysconfdir}/ntagentshield/agent.json
%config(noreplace) %{_sysconfdir}/ntagentshield/policies/default-policy.json
%{_bindir}/ntagentshield-agent
%{_bindir}/ntagentshield-sensor
%{_bindir}/ntagentshield-response
%{_bindir}/ntagentshield-doctor
%{_unitdir}/ntagentshield-agent.service
%{_unitdir}/ntagentshield-sensor.service
%{_unitdir}/ntagentshield-response.service
%{_unitdir}/ntagentshield-tracefs.service
