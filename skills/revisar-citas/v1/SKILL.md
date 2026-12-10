---
name: revisar-citas
description: Check that every answer line ends with a valid source citation and return the failing lines when any citation is missing. Use for the PC-0028 review check.
version: v1
---
Return `approved` when every line ends with `[source:<id>]`, else `changes_requested` with the failing lines.
