"""Pruebas de FORJA.

Las pruebas crean sus propias bases temporales con ejecutores simulados. Para que sean
herméticas también cuando las ejecuta una tarea de FORJA (por ejemplo, la validación de una
misión), se retira la marca de intento heredada: la guarda de recursión protege la base de la
misión en curso, que además conserva su lock. Las pruebas de la guarda fijan la marca de forma
explícita con `patch.dict`.
"""

import os

os.environ.pop("FORJA_MISSION_ATTEMPT", None)
