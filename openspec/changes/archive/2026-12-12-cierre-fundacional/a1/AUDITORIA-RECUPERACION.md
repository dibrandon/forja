# Auditoría de la recuperación de A1

Codex, 12/12/2026. Expediente privado en D:\dev\forja-misiones\cierre-fundacional\retirada-dwforge.

## Comprobaciones previas

- El registro admin.log acredita la aplicación de A1 sobre cuatro raíces y la retirada mediante
  icacls de las ACE raíz. El recuento final solo inspeccionó esas raíces. La copia previa
  usa /save sin /T y contiene una DACL por raíz. No contiene propietarios ni DACL de
  los descendientes. Las dos pasadas de A1 carecen de un inventario original por objeto.
- Los propietarios de la raíz principal y del worktree v1.3 se verificaron como el usuario
  de A1. La cuenta de los objetos dañados se debe reconciliar con la auditoría privilegiada.
  La lectura ordinaria del archivo de control previamente inaccesible sigue pendiente de
  verificarse tras la reparación.
- El reparador preparado durante A1 quitaba cualquier ACE Deny estándar de ese SID, usaba
  comodines que incluían carpetas de ensayo, y podía generar el marcador de fin aunque las
  pasadas hubiesen fallado. Su enumeración ordinaria dependía del acceso de la cuenta.
- El ensayo independiente en tres objetos desechables detectó además que la escritura con
  SetKernelObjectSecurity perdía el indicador de herencia automática. La corrección solicita
  conservar ese indicador y verifica de nuevo todos los objetos. El segundo ensayo conservó
  propietarios, grupo, DACL y atributos salvo las dos ACE previstas.

El procedimiento revisado fija las cuatro raíces que figuran en admin.log, compara las
DACL de raíz con las originales y abre los objetos y directorios con semántica de respaldo.
Conserva una instantánea privada completa antes de escribir. Solo acepta las ACE Deny
heredadas con la máscara y las banderas del comando aplicado en A1. Un error de listado,
lectura o escritura impide un resultado verificado. Se comprueba la identidad del objeto,
sus enlaces físicos, propietario, grupo, indicadores y todas las ACE no afectadas. Los
puntos de reanálisis se inventarían sin seguir sus destinos.

Las instantáneas nuevas permiten comprobar qué cambió en la reparación. La identidad
histórica de todas las DACL y propietarios descendientes queda indeterminada donde A1
carece de evidencia previa. Una ACE anterior con firma idéntica no se puede distinguir de
una residual. La comparación de las raíces y la verificación posterior no cubren esa laguna.

## Resultado en el host

- Las cuatro DACL raíz coincidieron con los respaldos previos de A1. La primera UAC pasó el
  ensayo con un archivo administrado por otro propietario y se detuvo antes de escribir en DW
  Forge. Los archivos de `icacls /save` usaban UTF-16LE sin BOM. Tras cotejar las cuatro DACL con
  la lectura corregida, la segunda UAC completó la reparación a las 13:06 CET.
- El recorrido elevado comprobó 87.978 objetos sin errores y retiró 76.248 ACE heredadas,
  una por objeto, todas de objetos cuyo propietario era `CodexSandboxOffline`. Se verificaron
  los propietarios, el grupo, los indicadores de la DACL y las demás ACE contra el inventario
  de la propia reparación. Las tres huellas SHA-256 reproducen las instantáneas y el registro.
- Una comprobación independiente con el usuario normal cotejó los descriptores guardados antes
  y después, enumeró 8.943 directorios y abrió 79.035 archivos. Incluyó las cuatro copias de
  `node_modules/.bin/acorn` del árbol. No hubo errores de lectura ni de enumeración.

[Microsoft Learn, indicadores de herencia](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-setsecuritydescriptorcontrol)
· [Microsoft Learn, enumeración por identificador](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getfileinformationbyhandleex)
