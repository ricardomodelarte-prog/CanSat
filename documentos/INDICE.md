# Índice de documentos

Copias locales de los documentos del proyecto CanSat 2026-2027 que están en Google Drive.

| Documento | Archivos | Original en Drive | Fecha de la copia | Última modificación en Drive |
|---|---|---|---|---|
| PDR (informe de diseño preliminar) | `privado/PDR.pdf`, `privado/PDR.docx` | [Abrir](https://docs.google.com/document/d/1FuFk41ELdSOvNSPxC4Wac4NLCpsBU5BEGjGYtKyX6S8/edit) | 2026-12-17 | 2026-12-17 17:52 UTC |
| Lista de tareas | `lista-de-tareas.pdf`, `lista-de-tareas.md` | [Abrir](https://docs.google.com/document/d/1zFc1v1KwPb0g9H2E07mw9IE9D5MyVGjt6WOUD4dOjPU/edit) | 2026-12-18 | 2026-12-18 11:13 UTC |
| Guía de componentes | `guia-de-componentes.pdf`, `guia-de-componentes.md` | [Abrir](https://docs.google.com/document/d/1C8ZDFClbnVQ28v1eB97M27T-HRyXP_D2JHT6byU09tw/edit) | 2026-12-18 | 2026-12-18 11:13 UTC |
| Guía de montaje | El original es [`docs/guia-de-montaje.md`](../docs/guia-de-montaje.md); el Doc es una copia **sin los dibujos** (están en `docs/img/`) | [Abrir](https://docs.google.com/document/d/12dXXRpoJmgWVBdLTncR_B8_fUwuxU8_hQXnVXbVaIic/edit) | 2026-12-18 (Doc creado desde el repositorio) | 2026-12-18 11:53 UTC |
| Manual completo | `manual-completo.pdf`, `manual-completo.md` (fuentes en `docs/manual/`) | [Abrir](https://docs.google.com/document/d/11s0HAza6t_-NftCf5Z0vsZjogqej7YR6yAxLIXJuGRA/edit) | 2026-12-18 | 2026-12-18 11:41 UTC |

## Notas

- **El original de Drive es el que manda.** Estas copias son una instantánea de la fecha indicada. Si hay diferencias, vale lo que dice Drive.
- **`privado/` contiene datos personales.** Hay que quitar esa carpeta antes de hacer público el repositorio, y también de su historial de git (por ejemplo con `git filter-repo --path documentos/privado --invert-paths`). Borrarla solo en un commit nuevo no basta, porque los archivos seguirían en los commits anteriores.
- **Los commits `2df38bf`, `e5d312e` y `4adc41e` también tienen datos personales:** en esos commits, `docs/manual/construir.py` tiene una expresión regular con apellidos y el nombre del centro. La versión actual ya no la tiene (lee la lista de un archivo fuera del proyecto). Antes de hacer público el repositorio hay que limpiar también ese archivo del historial, por ejemplo con `git filter-repo --replace-text`, y comprobar el resultado con `git grep` en todos los commits.
