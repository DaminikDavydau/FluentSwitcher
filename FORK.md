# This fork

A personal build of FluentSwitcher used only for the automatic EN ↔ RU layout switch, with its journal as the source
of accuracy statistics. Branch `my-autoswitch`; `main` mirrors upstream. Changes are kept small so that upstream
releases merge cleanly. Every change is marked `fork:` in the code.

| Change | Where |
|---|---|
| Defaults: `autoswitch` and `autoswitch_journal` on, `caret_flag` 0, `fix_lone_i` off | `src/Settings.h` |
| The program never updates itself (`kForkNoProgramUpdates`): an update would install upstream over the fork. Rules files still download daily, independent of `check_updates` | `src/gui2/main.cpp` |
| Journal event labels are not localized (`switched`, `switched back`, `by hand`) | `src/WorkerImplement.cpp` (`Journal`) |
| Journal rotation keeps every file (`autoswitch.YYYYMMDD-HHMMSS.log`) instead of overwriting `autoswitch.old.log` | `src/WorkerImplement.cpp` (`WriteJournalLine`) |
| Windows Terminal (`CASCADIA_HOSTING_WINDOW_CLASS`) is checked by the process tree like a classic console: allowed when a program from `autoswitch_console` runs in it and no password-asking program (ssh, sudo, …) does; one started by a listed program (bash.exe run by claude.exe for its commands) does not count | `src/ConsolePrograms.h` |
| A word fixed by hand goes to "Always switch" on the first fix (upstream: the third). Undo → "Never switch" stays at three | `src/gui2/main.cpp` (`countToList`, `need`) |
| `tools/as_stats.py`: precision, recall, wrong and missed words from the journal | new |

Build: GitHub Actions, `gh workflow run build.yml --ref my-autoswitch` (installer + zip in the run artifacts).
