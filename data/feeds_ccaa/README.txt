Coloque aquí feeds JSON por CCAA con el formato:
{
  "cursos": [ { ...campos de Curso... } ],
  "centros": [ { ...campos de Centro... } ]
}

Se referencian desde data/feeds_ccaa.json. Puede usar rutas locales o URLs https.
Los feeds marcados como enabled=false no se cargan automáticamente (el adaptador ccaa
intenta leerlos y reporta aviso si no existen; active/edite según disponibilidad real).
