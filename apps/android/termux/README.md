# BuscaCursos SEPE para Termux (Android)

Ejecuta el núcleo completo en Python (biblioteca estándar) dentro de Termux, sin root ni paquetes de terceros.

## Instalación

Copia la carpeta del proyecto al móvil (por ejemplo `/sdcard/Download/busca-cursos-sepe-gratis-6000`) y ejecuta:

```bash
pkg update -y && pkg install -y python curl
bash apps/android/termux/install-termux.sh
```

## Uso

| Comando | Descripción |
| --- | --- |
| `buscacursos` | Menú TUI interactivo (buscar, fichas, exportar, preinscripción, actualizar, verificar) |
| `buscacursos web` | Interfaz gráfica local en `http://127.0.0.1:8080/` (se abre con `termux-open-url`) |
| `buscacursos buscar -q "cocina" --fuente sepe` | Búsqueda por palabras clave y fuente |
| `buscacursos curso CUR-SEPE-001 --pdf ficha.pdf` | Guarda la descripción del curso en PDF (también `--docx`, `--csv`) |
| `buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002 -o listado.csv` | Selección múltiple en CSV |
| `buscacursos inscribir --curso CUR-SEPE-001 --interactivo` | Formulario de preinscripción local |
| `buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json` | Actualiza cursos y centros |
| `buscacursos verificar` | Comprueba la integridad de los datos |

Los ficheros generados (PDF, DOCX, CSV) quedan en `$HOME/buscacursos` y se pueden abrir con cualquier visor de Android o copiar a `/sdcard/Download`.
