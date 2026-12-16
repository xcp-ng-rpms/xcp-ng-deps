Name:           xcp-ng-deps
Version:        8.99
Release:        3.0.ydi.1%{?dist}
Summary:        A meta package pulling all needed dependencies for XCP-ng
# License covers this spec file
License:        GPLv2
URL:            https://xcp-ng.org

BuildArch:      noarch

# core distro in addition to Alma's @core
# Requires: almalinux-repos
Requires: bzip2
Requires: cronie-noanacron
# Requires: gdisk
Requires: grub2-efi
Requires: kernel-xcpng
Requires: openssh-server
Requires: rootfiles
# Requires: rsyslog
Requires: smartmontools
Requires: tar
Requires: usbutils
Requires: wget
Requires: which

## legacy core distro, somewhat deprecated?
# hostnamectl is the systemd-world way
Requires: hostname

# core XCP-ng distro
Requires: xcp-ng-config
Requires: xcp-ng-release
Requires: xcp-ng-release-config
Requires: xen-hypervisor-elf

# Additional niceties
Requires: bash-completion
Requires: cryptsetup
Requires: file
Requires: htop
Requires: iftop
Requires: lsof
Requires: man-db
Requires: mdadm
Requires: memtest86+
Requires: nano
Requires: netcat
# Requires: net-snmp
Requires: nvme-cli
Requires: openssh-clients
Requires: parted
# Requires: rsync
Requires: screen
Requires: strace
# Requires: sudo
Requires: systemtap-runtime
Requires: tcpdump
Requires: tmux
Requires: traceroute
Requires: unzip
Requires: vim-minimal
Requires: zip

# iptables-services-1.8.10-15.fc41 requires /usr/sbin/restorecon
Requires: policycoreutils

# deps that should live somewhere else
Requires: chrony
Requires: cifs-utils
Requires: efibootmgr
Requires: iptables-legacy
Requires: iptables-services
Requires: iptables-utils
Requires: iscsi-initiator-utils

# hardware support
# Requires: aic94xx-firmware
Requires: linux-firmware
# Requires: vendor-drivers

# linux-firmware Recommends the amd ucode but not the intel one
Requires: amd-ucode-firmware
Requires: microcode_ctl

# XAPI stack (many should instead be Req'd by other packages)
Requires: xapi-core
Requires: blktap
# Requires: control-slice
# XAPI chokes on nvidia GPUs without that package
# Requires: gpumon
Requires: guest-templates-json
Requires: guest-templates-json-data-linux
Requires: guest-templates-json-data-other
Requires: guest-templates-json-data-windows
# Requires: host-upgrade-plugin
Requires: rrdd-plugins
Requires: sm-cli
Requires: varstored
Requires: varstored-tools
Requires: vncterm
# Requires: vncsnapshot
# Requires: wsproxy
Requires: xapi-nbd
# Requires: xapi-storage-script
Requires: xapi-tests
Requires: xcp-featured
# Requires: xcp-ng-plymouth-theme
Requires: xcp-ng-pv-tools
Requires: xcp-ng-xapi-plugins
Requires: xcp-rrdd
# only Recommends:'d by kexec-tools for now
Requires: xen-crashdump-analyser
Requires: xenopsd-cli
Requires: xenopsd-xc
Requires: xenserver-status-report
# Requires: xha
Requires: xo-lite
Requires: xsconsole

# XAPI stack dependencies (most should instead be Req'd by other packages)
Requires: e2fsprogs
# used by xs-fcoe (not functional today) and pulls lldpad
#Requires: fcoe-utils
Requires: nfs-utils
Requires: samba-client
Requires: samba-winbind-clients

# XAPI stack add-ons
Requires: irqbalance
# Requires: kpatch
Requires: kexec-tools
Requires: vcputune

# Required in the installed host by host-installer
Requires: dnf-plugins-core

# Unversioned requires, sorted alphabetically, unreviewed
# Requires: dracut-network
# Requires: gnupg2
# Requires: ipset
# Requires: makedumpfile
# Requires: pmtools
# Requires: policycoreutils
# Requires: redhat-lsb-core
# Requires: redhat-lsb-submod-security
# Requires: sysfsutils
# Requires: sysstat
# Requires: system-config-firewall-tui
# Requires: vendor-update-keys
# Requires: xdelta
# Requires: xenserver-dracut

%description
This package has dependencies to all the packages that make a XCP-ng server.

Keep it installed to make sure that future updates will pull additional
packages needed by the newer version of XCP-ng.

%post
if [ $1 -gt 1 ]; then
    > %{_localstatedir}/lib/rpm-state/%{name}-%{version}-%{release}-update
fi

%posttrans
if [ -e %{_localstatedir}/lib/rpm-state/%{name}-%{version}-%{release}-update ]; then
    rm %{_localstatedir}/lib/rpm-state/%{name}-%{version}-%{release}-update
# XCP-ng 8.2: commented out, ough to be fixed upstream now
#    # Update from 8.0: fix systemd symlinks
#    # REVIEW ME NEXT UPGRADE SINCE CITRIX WILL HAVE FIXED IT DIFFERENTLY
#    systemctl enable vm.slice >/dev/null 2>&1 || :
#    systemctl enable sm-mpath-root.service >/dev/null 2>&1 || :
    # rsyslog.service symlink may be wrong
    LINK=$(readlink /etc/systemd/system/multi-user.target.wants/rsyslog.service)
    if [ "$LINK" == "/usr/lib/systemd/system/rsyslog.service" ]; then
        systemctl disable rsyslog >/dev/null 2>&1 || :
        systemctl enable rsyslog >/dev/null 2>&1 || :
    fi
fi

%triggerin -- screen
changes=$(rpm --verify screen)
if [ -z "$changes" ] ; then
    echo "TODO: Revert screen hotfix for BZ#2385964 in xcp-ng-deps.spec"
else
    echo "TODO: Hotfixing screen: https://bugzilla.redhat.com/show_bug.cgi?id=2385964#c3"
    rpm -q --qf '[%{FILEMODES:octal} %{FILEUSERNAME}:%{FILEGROUPNAME} %{FILENAMES}\n]' "screen" \
        | while read -r modes owner path; do
        chown --changes --no-dereference "$owner" "$path"  # Don't clear +s bit on links
        [ -L "$path" ] || chmod --changes "${modes: -4}" "$path"  # Skip 2 first digits (for file types)
    done
    rpm --verify screen
fi

%files

%changelog
* Wed Dec 16 2026 Philippe Coval <philippe.coval@vates.tech> - 8.99-3.0.ydi.1.1
- Hotfix for screen packaging bug on perms/owners (BZ#2385964)

* Mon Dec 14 2026 Yann Dirson <yann.dirson@vates.tech> - 8.99-3.0.ydi.1
- Bring back iptables-services

* Mon Dec 14 2026 Yann Dirson <yann.dirson@vates.tech> - 8.99-3
- Stop pulling fcoe-utils

* Fri Dec 11 2026 Yann Dirson <yann.dirson@vates.tech> - 8.99-2
- Include amd-ucode-firmware and microcode_ctl
- Include tar, hostname

* Thu Dec 03 2026 Yann Dirson <yann.dirson@vates.tech> - 8.99-1
- Base for 9.0 based on Alma 10
- Include missing %%{dist} in Release
- Drop Obsoletes clauses
- Drop duplicate Requires that are or were pulled from other packages
- Stop pulling obsolete packages
- Include dnf-plugins-core
- Pull xen-hypervisor-elf, as xen-hypervisor since 4.20 only contains EFI binaries
- Directly pull xapi-core guest-templates-json, only pulled in 8.3 by indirect ways
- Install more convenience packages: man-db netcat nvme-cli tmux

* Mon Mar 02 2026 Philippe Coval <philippe.coval@vates.tech> - 8.3-14
- Require traceroute

* Thu Nov 28 2024 Benjamin Reis <benjamin.reis@vates.tech> - 8.3-13
- Require vim-minimal

* Fri Oct 25 2024 Yann Dirson <yann.dirson@vates.tech> - 8.3-12
- Require python2-xapi-storage not obsolete xapi-storage

* Mon Aug 12 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.3-11
- Obsolete unused package oprofile

* Tue Jul 09 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.3-10
- Remove dependency to gnu-free-sans-fonts, not required by anything anymore

* Fri Jul 05 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.3-9
- Remove dependency to fontconfig, which was cut from xcp-ng-plymouth-theme already

* Thu May 30 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.3-8
- Don't require gfs2-utils, which isn't used in XCP-ng

* Mon Sep 18 2023 Yann Dirson <yann.dirson@vates.fr> - 8.3-7
- Add libverto-tevent as explicit require

* Thu Sep 14 2023 Thierry Escande <thierry.escande@vates.tech> - 8.3-6
- Requires xo-lite

* Thu Mar 16 2023 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.3-5
- Remove dlm, dlm-lib, corosync and corosynclib
- We don't use XS's clustering feature which means we don't need them

* Wed Feb 15 2023 Yann Dirson <yann.dirson@vates.fr> - 8.3-4
- Requires grubby

* Thu Dec 08 2022 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.3-3
- Remove and obsolete linux-guest-loader and linux-guest-loader-data

* Tue Oct 25 2022 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.3-2
- Require varstored instead of uefistored

* Mon Sep 05 2022 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.3-1
- Update to 8.3
- Remove the third digit from the version
- First batch of changes on Requires and Obsoletes
- Removing Requires and obsoleting: pbis-open, pbis-open-upgrade, sm-rawhba, vhostmd
- Removing Requires but already obsoleted elsewhere: microcode_ctl, rrd2csv
- Requires NOT added for xapi-rrd2csv as rrdd-plugins already requires it

* Tue Jan 18 2022 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-12
- Remove dep to bugtool-conn-test, obsoleted by xenserver-status-report
- Remove dep to xenserver-transfer-vm, obsoleted by xcp-ng-deps itself

* Mon Dec 20 2021 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-11
- Sync with CH 8.2.1: obsolete xenserver-transfer-vm

* Wed Nov 25 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-10
- Add dependency to varstored-tools
- Related to https://github.com/xcp-ng/xcp/issues/458

* Wed Nov 04 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-9
- Remove security-tools RPM, not used in our context

* Fri Aug 14 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-8
- Obsolete dummy xcp-ng-secureboot-certs, not required by varstored anymore
- Comment out part of posttrans systemd services enabling, should now be fixed

* Thu Aug 13 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-7
- Re-add dependency to gpumon now that we built a stub one

* Thu Aug 13 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-6
- Add dependency to uefistored

* Tue Jul 07 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-5
- Require security-tools and xapi-xe, since they are...
- ... not pulled by xenserver-firstboot anymore
- Require xenospd-cli, not pulled by anything else...
- ... (xenops-cli used to be pulled by xenopsd)

* Tue Jul 07 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-4
- Remove dependency to xs-openssl, it is only a build dep

* Mon Jul 06 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-3
- Remove dependency to varstored for 8.2 alpha

* Mon Jul 06 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-2
- Remove dependency to gpumon for 8.2 alpha

* Wed Jul 01 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.2.0-1
- Update for XCP-ng 8.2
- First update of deps, to be refined after tests
- Remove guest-templates-json-data-xenapp
- Remove ocaml-xenops-tools
- Remove and obsolete xenserver-firstboot
- Add iproute-tc
- Add xs-openssl
- Replace stunnel_xs with stunnel
- Replace gnupg with gnupg2

* Fri Apr 03 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.1.0-10
- Restore dependency to gpumon. XAPI chokes on nvidia gpus without it
- Don't enable the chronyd and chrony-wait services here anymore
- (It's now done as a triggerin in xcp-ng-release-config)

* Wed Mar 25 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.1.0-8
- Fix missing or wrong systemd symlinks after an update (CH upstream bug)
- Remove old POST script, not needed in 8.x anymore

* Tue Feb 04 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.1.0-6
- Obsolete gpumon to avoid upgrade failures

* Wed Jan 29 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.1.0-5
- Remove gpumon

* Mon Jan 20 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.1.0-4
- Re-add varstored and varstored-tools

* Tue Jan 14 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.1.0-3
- Do not obsolete autogen-libopts, we need it

* Mon Jan 13 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.1.0-2
- Temporarily remove dependency to varstored and varstored-tools

* Fri Dec 20 2019 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.1.0-1
- Update for XCP-ng 8.1

* Thu Jun 27 2019 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.0.0-6
- Add kpatch back
- See https://github.com/xcp-ng/xcp/issues/209

* Tue Jun 25 2019 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.0.0-5
- Add yum-utils

* Mon Jun 03 2019 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.0.0-4
- Add htop, iftop and cryptsetup

* Mon Jun 03 2019 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.0.0-3
- Renamed xcp-ng-updater to xcp-ng-xapi-plugins

* Thu May 02 2019 Samuel Verschelde <stormi-xcp@ylix.fr> - 8.0.0-2
- Update for XCP-ng 8.0.0
- Added iptables, varstored and varstored-tools to Requires
- Removed xen-device-model, xengt-modules, xenopsd-xenlight and xcp-ng-center from Requires
- Removed systemd-networkd from Requires
- Obsoleted those packages

* Wed Oct 03 2018 Samuel Verschelde <stormi-xcp@ylix.fr> - 7.6.0-4
- Don't obsolete QLogic and Emulex packages, so that it's still
  possible to install them from the vendors' sites.

* Thu Sep 20 2018 Samuel Verschelde <stormi-xcp@ylix.fr> - 7.6.0-2
- Obsolete packages to be removed during upgrade to 7.6 or higher

* Fri Sep 14 2018 Samuel Verschelde <stormi-xcp@ylix.fr> - 7.6.0-1
- Update for XCP-ng 7.6.0, work in progress

* Wed Jul 25 2018 Samuel Verschelde <stormi-xcp@ylix.fr> - 7.5.0-1
- Initial package
