# Changelog

## 0.1.1 (2027-01-01)

- Fixed: the installer stopped with "could not find a llama.cpp build". llama.cpp's stable releases no longer
  carry builds, so the installer now follows them to the matching nightly build.
- Fixed: the GPU build of llama.cpp would not start on a minimal system because `libgomp1` was not installed.
- Fixed: the clone address in the README was a placeholder.
- Fixed: the coding workspace tests failed when run from a fresh checkout, and used the live data folder.
- Added: a downloadable release archive, install tests on every push, a contributing guide and issue forms.

## 0.1.0 (2026-11-07)

First public release: modelbench (bench, classic chat, coding workspace), boxagent, hf-fetch and the optional
terminal.. agent, installed on llama-swap + llama.cpp by `install.sh`.
