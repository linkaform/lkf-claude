# Git: ramas, commits y punteros

> Cómo se commitea en los repos de Clave 10 sin romperle el checkout a nadie.
> Para PRs en `clave10` y `clave10-app` ver `pull_requests.md`.

## Commits

- Solo rutas explícitas: `git add <ruta>`. Nunca `git add -A` ni `git add .`:
  casi siempre hay cambios ajenos sin commit en el checkout.
- Mensaje corto de una línea: `tipo: descripción` (`fix:`, `feat:`,
  `chore:`, `refactor:`). Si hay varios commits largos sin pushear, júntalos
  (`git reset --soft HEAD~N` y un commit).
- Sin líneas `Co-Authored-By` de Claude en commits ni PRs.
- Commit, cherry-pick y push necesitan el OK del usuario, cada vez, aunque el
  flujo ya esté acordado.
- Rama: `tipo/folio` o `tipo/descripcion-corta`. Nunca `<nombre>/<folio>`.
  Se borra (local y remota) después del merge.

## `modules` (ramas por cuenta)

`./lkf workwith <dominio>` deja `addons/modules` en la rama de la cuenta y le
mergea `origin/master`. Por eso:

- **Cambio general → `master`**, en una rama desde `origin/master` sin mover
  el checkout:
  ```bash
  git -C addons/modules worktree add -b fix/x ../modules-x origin/master
  git diff origin/master -- <archivo> > p.patch   # en el checkout
  git -C ../modules-x apply p.patch               # en el worktree
  ```
  Commit, push y PR desde el worktree; luego descarta el cambio local del
  checkout, `worktree remove` y borra la rama local.
- **Nunca cherry-pick a ramas de cuenta** por iniciativa propia, ni para que
  el entorno local "lo sirva". Si hace falta el archivo, déjalo sin trackear o
  pregunta. Las ramas de cuenta reciben master con `workwith`.
- **Fix que es solo de una cuenta**: va en su rama, sin el merge de master que
  dejó `workwith`: `git stash`, `git reset --hard origin/<rama>`,
  `git stash pop`, commit del archivo y push.
- **Algo que se prende solo en una cuenta** (descomentar una opción para
  probarla en una cuenta): se edita, se instala y **no se commitea**. Si queda
  commiteado, el siguiente que instale otra cuenta lo prende ahí. Guárdalo con
  stash al cambiar de cuenta (`workwith` exige `modules` limpio). Se commitea
  a master cuando ya está prendido en todas.
- Antes de tocar una cuenta, revisa su rama real en `accounts.ini`: puede
  haber secciones duplicadas que apuntan a la misma cuenta.

## Punteros de submódulos

Los commits del submódulo se pushean **antes** que el puntero. Un puntero a un
commit local rompe el clon de todos.

Para mover el puntero de `modules` en `addons` (o de `addons` en
`clave10-sdk`) a `master` sin cambiar la rama del checkout:

```bash
git update-index --cacheinfo 160000,<sha_de_master>,modules
git commit -m "chore: puntero modules"     # SIN pathspec
git ls-tree HEAD modules                   # verificar el sha
```

Con `git commit -- modules` git toma el HEAD del árbol de trabajo (la rama de
la cuenta, quizá con commits locales) e ignora el index. Para ver qué trae un
commit usa `git show --stat HEAD`, no `git diff HEAD~1` (ese compara contra el
árbol de trabajo).

## Front (`clave10`)

- Se commitea desde `master`, aunque el checkout esté en `staging` u otra
  rama. Si no está en master, usa un worktree de master (symlink a
  `node_modules`, copia de `.env.local`) para no mover la rama que monta el
  dev server.
- `yarn build` antes de cada commit; solo se commitea si pasa. Los warnings de
  ESLint previos no bloquean.
- Push a `master` = deploy en Vercel. Confírmalo antes.
