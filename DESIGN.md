# sebem design notes

These design notes explain why sebem keeps its inline audit report sorted, small and free of runtime dependencies.

Goal: inline audit for INI and config files. Non-goals: anything beyond that.

- Results sorted before printing.
- Works offline; nothing to install.
- There is no INI standard; every parser picks its own comment and escape rules, so this case is handled explicitly.
