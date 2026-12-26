#!/usr/bin/env bash
# Genera el paquete RPM (Fedora/RHEL/openSUSE) de BuscaCursos SEPE.
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")" && pwd)/.."
RAIZ="$(cd "$RAIZ" && pwd)"
VERSION="1.1.0"
TMP="${TMPDIR:-/tmp}/opencode/buscacursos-rpm"
rm -rf "$TMP"
mkdir -p "$TMP"/{BUILD,RPMS,SOURCES,SPECS,SRPMS} "$(dirname "$RAIZ/dist")"
cat > "$TMP/SPECS/buscacursos-sepe.spec" <<EOF
Name:           buscacursos-sepe
Version:        $VERSION
Release:        1%{?dist}
Summary:        Buscador de cursos del SEPE, gratuitos y privados
License:        MIT
BuildArch:      noarch
Requires:       python3 >= 3.9
%description
Aplicación para buscar cursos del SEPE, gratuitos y privados, consultar
centros de formación, exportar PDF/DOCX/CSV, preinscripción local y
actualización de datos, con GUI Tkinter, web local y CLI.
%install
mkdir -p %{buildroot}/usr/share/buscacursos %{buildroot}/usr/bin %{buildroot}/usr/share/applications
cp -r "$RAIZ/buscacursos" "$RAIZ/data" %{buildroot}/usr/share/buscacursos/
cp "$RAIZ/buscacursos.desktop" %{buildroot}/usr/share/applications/
cat > %{buildroot}/usr/bin/buscacursos <<'LAUNCH'
#!/usr/bin/env sh
export PYTHONPATH="/usr/share/buscacursos\${PYTHONPATH:+\$PYTHONPATH}"
exec python3 -m buscacursos "\$@"
LAUNCH
chmod 755 %{buildroot}/usr/bin/buscacursos
%files
/usr/bin/buscacursos
/usr/share/buscacursos
/usr/share/applications/buscacursos.desktop
%changelog
* Fri Dec 25 2026 BuscaCursos SEPE <buscacursos@example.org> - 1.1.0-1
- Primera versión estable
EOF
rpmbuild --define "_topdir $TMP" -bb "$TMP/SPECS/buscacursos-sepe.spec"
cp "$TMP"/RPMS/noarch/buscacursos-sepe-$VERSION-1*.rpm "$RAIZ/dist/"
ls -lh "$RAIZ/dist/"*.rpm
