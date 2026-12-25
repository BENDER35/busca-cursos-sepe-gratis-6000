#!/usr/bin/env python3
"""Sincronización bidireccional entre el mirror de GitHub y el de GitLab.

Uso típico (en CI o localmente):
  python3 scripts/mirror_sync.py --direction both

El script compara los SHA de ambas ramas y solo empuja cuando el cambio
todavía no existe en el destino, por lo que no genera bucles infinitos entre
los dos workflows. Si ambas ramas divergieron, fusiona localmente y empuja
el resultado a los dos remotos.
"""

from __future__ import annotations

import argparse
import base64
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
GITHUB_POR_DEFECTO = "https://github.com/BENDER35/busca-cursos-sepe-gratis-6000.git"
GITLAB_POR_DEFECTO = "https://gitlab.com/BENDER_5000/busca-cursos-sepe-gratis-6000.git"


def git(*args: str, check: bool = True, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=RAIZ, check=check, text=True,
                          capture_output=True, env=env)


def header_para(url: str, token: str) -> list[str]:
    if not token or not url.startswith("http"):
        return []
    if url.startswith("https://github.com/"):
        cred = f"x-access-token:{token}"
    else:
        cred = f"oauth2:{token}"
    b64 = base64.b64encode(cred.encode()).decode()
    return ["-c", f"http.extraheader=Authorization: Basic {b64}"]


def ensure_remote(nombre: str, url: str) -> None:
    actual = git("remote", "get-url", nombre, check=False)
    if actual.returncode == 0:
        if actual.stdout.strip() != url:
            git("remote", "set-url", nombre, url)
    else:
        git("remote", "add", nombre, url)


def fetch(nombre: str, url: str, token: str) -> None:
    git(*header_para(url, token), "fetch", "--no-tags", nombre)


def sha(ref: str) -> str | None:
    r = git("rev-parse", "--verify", ref, check=False)
    return r.stdout.strip() or None


def es_ancestro(a: str, b: str) -> bool:
    return git("merge-base", "--is-ancestor", a, b, check=False).returncode == 0


def push(nombre: str, url: str, token: str, rama: str) -> bool:
    destino = sha(f"{nombre}/{rama}")
    local = sha("HEAD")
    if destino == local:
        print(f"  {nombre}: ya sincronizado ({local[:8]})")
        return False
    if destino and es_ancestro(destino, local):
        print(f"  {nombre}: empujando {destino[:8]}..{local[:8]}")
        git(*header_para(url, token), "push", nombre, f"HEAD:refs/heads/{rama}")
        return True
    print(f"  {nombre}: el destino tiene commits propios; no se fuerza el empuje", file=sys.stderr)
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--github", default=os.environ.get("GITHUB_REPO", GITHUB_POR_DEFECTO))
    ap.add_argument("--gitlab", default=os.environ.get("GITLAB_REPO", GITLAB_POR_DEFECTO))
    ap.add_argument("--direction", choices=["both", "github-to-gitlab", "gitlab-to-github"],
                    default="both")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    gh_tok = os.environ.get("GITHUB_TOKEN", "")
    gl_tok = os.environ.get("GITLAB_TOKEN", "")
    ensure_remote("github", args.github)
    ensure_remote("gitlab", args.gitlab)
    if not args.dry_run:
        fetch("github", args.github, gh_tok)
        fetch("gitlab", args.gitlab, gl_tok)

    gh = sha(f"github/{args.branch}")
    gl = sha(f"gitlab/{args.branch}")
    print(f"github/{args.branch} = {gh}")
    print(f"gitlab/{args.branch} = {gl}")

    if args.dry_run:
        print("Modo --dry-run: no se realizan cambios")
        return 0

    local = sha("HEAD")
    origen = "github" if args.direction == "github-to-gitlab" else "gitlab"

    # Colocar HEAD en el commit más reciente del origen elegido.
    if args.direction == "github-to-gitlab" and gh:
        git("checkout", "-B", args.branch, gh)
    elif args.direction == "gitlab-to-github" and gl:
        git("checkout", "-B", args.branch, gl)
    elif gh and gl:
        if es_ancestro(gh, gl):
            git("checkout", "-B", args.branch, gl)
        elif es_ancestro(gl, gh):
            git("checkout", "-B", args.branch, gh)
        else:
            # Divergencia: fusionar la otra rama sobre la más reciente.
            base = gh if es_ancestro(local, gh) else (gl if es_ancestro(local, gl) else local)
            git("checkout", "-B", args.branch, base)
            otra = gl if base == gh else gh
            if otra and sha("HEAD") != otra:
                r = git("merge", "--no-edit", otra, check=False)
                if r.returncode != 0:
                    print("Conflicto al fusionar los mirrors; resolver manualmente.", file=sys.stderr)
                    print(r.stdout + r.stderr, file=sys.stderr)
                    return 1
    elif gh or gl:
        git("checkout", "-B", args.branch, gh or gl)

    if args.direction == "github-to-gitlab":
        destinos = [("gitlab", args.gitlab, gl_tok)]
    elif args.direction == "gitlab-to-github":
        destinos = [("github", args.github, gh_tok)]
    else:
        destinos = [("github", args.github, gh_tok), ("gitlab", args.gitlab, gl_tok)]
    for nombre, url, token in destinos:
        push(nombre, url, token, args.branch)
        r = git(*header_para(url, token), "push", nombre, "--tags", check=False)
        if r.returncode != 0:
            print(f"  Aviso: no se pudieron sincronizar etiquetas a {nombre}: {r.stderr.strip()}",
                  file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
