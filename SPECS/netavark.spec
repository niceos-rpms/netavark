%global with_debug 0
%if 0%{?with_debug}
%global _find_debuginfo_dwz_opts %{nil}
%global _dwz_low_mem_die_limit 0
%else
%global debug_package %{nil}
%endif

# RU: Версия в формате X.Y (для зависимости на aardvark-dns).
# EN: Version in X.Y format (for aardvark-dns dependency).
%define major_minor %((v=%{version}; echo ${v%.*}))

Name:           netavark
Epoch:          1
Version:        1.17.2
Release:        1%{?dist}
Summary:        OCI container network stack
Summary(ru):    Сетевой стек OCI-контейнеров

License:        Apache-2.0 AND BSD-3-Clause AND MIT
URL:            https://github.com/containers/netavark
ExclusiveArch:  aarch64 ppc64le s390x x86_64

# RU: Исходники и вендорные зависимости (offline-сборка).
# EN: Sources and vendored dependencies (offline build).
Source0:        %{url}/archive/v%{version}.tar.gz
Source1:        %{url}/releases/download/v%{version}/%{name}-v%{version}-vendor.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

# RU: Минимальные зависимости для сборки и рантайма.
# EN: Minimal build and runtime dependencies.
BuildRequires:  cargo
BuildRequires:  go-md2man
BuildRequires:  make
BuildRequires:  protobuf-c
BuildRequires:  protobuf-compiler
BuildRequires:  systemd
BuildRequires:  systemd-devel

Requires:       aardvark-dns >= %{epoch}:%{major_minor}
Requires:       iptables
Provides:       container-network-stack = 2

%description
Netavark is a network stack for containers (Podman and other OCI-compatible
engines). It configures interfaces, NAT/forwarding, and integrates with DNS via
aardvark-dns. It supports rootless mode, IPv4/IPv6, and MACVLAN.

%description -l ru
Netavark — сетевой стек для контейнеров (Podman и другие OCI-совместимые),
выполняющий настройку интерфейсов, NAT/форвардинга и интеграцию с DNS через
aardvark-dns. Поддерживает rootless-режим, IPv4/IPv6 и MACVLAN.

%prep
%autosetup -n %{name}-%{version}

# RU: Разворачиваем вендорный архив зависимостей в ./vendor и настраиваем cargo на offline.
# EN: Unpack vendored dependencies into ./vendor and configure cargo for offline mode.
tar -xf %{SOURCE1}
# RU: Папка обычно называется netavark-vX.Y.Z-vendor и содержит подкаталог vendor/.
# EN: The directory is usually named netavark-vX.Y.Z-vendor and contains a vendor/ subdir.
if [ -d "%{name}-v%{version}-vendor/vendor" ]; then
    mv "%{name}-v%{version}-vendor/vendor" ./vendor
    # RU: Сохраняем метаданные вендоринга (не обязательно).
    # EN: Preserve vendoring metadata (optional).
    cp -af "%{name}-v%{version}-vendor"/cargo-vendor.txt . 2>/dev/null || :
    cp -af "%{name}-v%{version}-vendor"/LICENSE* . 2>/dev/null || :
    rm -rf "%{name}-v%{version}-vendor"
fi

mkdir -p .cargo
cat > .cargo/config <<'EOF'
[source.crates-io]
replace-with = "vendored-sources"
[source.vendored-sources]
directory = "vendor"
EOF

%build
# RU: Фаервол по умолчанию — iptables (для NiceOS).
# EN: Default firewall backend is iptables (for NiceOS).
export NETAVARK_DEFAULT_FW=iptables

# RU: Offline-сборка с локальным vendor.
# EN: Offline build with local vendor directory.
export CARGO_NET_OFFLINE=true
# RU: (Опционально) изолировать кэш cargo в пределах билда.
# EN: (Optional) isolate cargo cache within the build root.
export CARGO_HOME=%{_builddir}/.cargo_home

# RU: Сборка бинарников и генерация man-страниц.
# EN: Build binaries and generate man pages.
%{__make} CARGO="cargo" build
pushd docs
%{__make}
popd

%install
%{__make} DESTDIR=%{buildroot} PREFIX=%{_prefix} install

%preun
%systemd_preun %{name}-dhcp-proxy.service
%systemd_preun %{name}-firewalld-reload.service
%systemd_preun %{name}-nftables-reload.service

%postun
%systemd_postun %{name}-dhcp-proxy.service
%systemd_postun %{name}-firewalld-reload.service
%systemd_postun %{name}-nftables-reload.service


%files
%license LICENSE
# RU: Если после %prep присутствуют файлы LICENSE.dependencies/cargo-vendor.txt — можно упаковать.
# EN: If LICENSE.dependencies/cargo-vendor.txt exist after %prep, they may be packaged.
# %license LICENSE.dependencies
# %license cargo-vendor.txt
%dir %{_libexecdir}/podman
%{_libexecdir}/podman/%{name}*
%{_mandir}/man1/%{name}.1*
%{_mandir}/man7/%{name}-firewalld.7*
%{_unitdir}/%{name}-dhcp-proxy.service
%{_unitdir}/%{name}-dhcp-proxy.socket
%{_unitdir}/%{name}-firewalld-reload.service
%{_unitdir}/%{name}-nftables-reload.service

%changelog
* Tue Apr 28 2026 ООО "НАЙС СОФТ ГРУПП" <niceos@ncsgp.ru> - 1.17.2-1
- EN: - Update netavark to 1.17.2: fix MTU detection routing table bug and netlink serialization errors
- RU: - Обновление netavark до 1.17.2: исправление ошибки определения MTU и ошибок сериализации netlink


* Sun Jan 11 2026 NiceOS Team <niceos@ncsgp.ru> - 1.15.2-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
