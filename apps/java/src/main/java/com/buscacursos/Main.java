package com.buscacursos;

import java.nio.file.Path;

/** Punto de entrada único: GUI por defecto, CLI si se pasan argumentos. */
public final class Main {
    public static void main(String[] args) throws Exception {
        Path raiz = Path.of(System.getProperty("buscacursos.raiz",
                System.getProperty("user.dir")));
        Core core = new Core(raiz);
        if (args.length == 0 || args[0].equals("gui")) {
            SwingUI.lanzar(core);
        } else {
            Cli.ejecutar(core, args);
        }
    }
}
