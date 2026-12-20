# Publishing and maintenance

[简体中文](publishing.md) | English

## Submitting to lutris.net

### Target entry

- The game entry already exists: `https://lutris.net/games/arknights-endfield/`. Do not create a duplicate game entry.
- **Add a new China-server installer** under the existing entry. Do not overwrite the international `arknights-endfield-launcher` script.

### Suggested form fields

| Field | Suggested value |
|---|---|
| Version | `Launcher (CN)` |
| Runner | `wine` |
| Description | `Install Arknights: Endfield (China mainland official server) via the official Hypergryph launcher.` |
| Credits | `Based on arknights-endfield-launcher (https://lutris.net/games/arknights-endfield-launcher); maintained in loficore/endfield-cn-lutris` |

Use the following English notes (keeps the listing readable for moderators and international users):

```text
Requires DW-Proton (tested with dwproton-11.0-19, Lutris runner directory dwproton-11.0-19-x86_64) and a fully initialized Lutris runtime (including D3D Extras).
On Flatpak Lutris, fully restart Lutris after an NVIDIA GL extension update before launching the game.
China mainland official server (channel=1, sub_channel=1) only. Linux is not officially supported.
Guide, diagnostics and compatibility matrix: https://github.com/loficore/endfield-cn-lutris
```

### Script body

The lutris.net web form normally treats Version / Description / Notes / Credits / Runner as separate fields and expects only the YAML body under `script:` (`files` / `game` / `installer`) in the script box. Print the ready-to-paste body from the repository file:

```bash
python3 - <<'PY'
import yaml
data = yaml.safe_load(open("installers/arknights-endfield-launcher-cn.yml", encoding="utf-8"))
print(yaml.safe_dump(data["script"], allow_unicode=True, sort_keys=False))
PY
```

If the form explicitly asks for the full YAML, paste the complete `installers/arknights-endfield-launcher-cn.yml` file instead.

### Steps

1. Sign in to your lutris.net account and open `https://lutris.net/games/arknights-endfield/`.
2. Under the installer list, click **Write a new installer** (the exact wording/placement may vary by site version; if you only see **Suggest changes** after signing in, use it to request adding a China-server installer, or ask Lutris moderators/forum for the current entry point).
3. Fill in Version / Runner / Description / Notes / Credits and paste the script body.
4. Submitted installers must be approved by a **moderator** before becoming public. The draft can be tested from the installer list on the game page while waiting for review.
5. After approval, update the status in `README.md`, `README.en.md` and `docs/compatibility-matrix.md`. Put detailed Chinese/English notes in this repository and link to it from the listing.

### Pre-submission checklist (aligned with Lutris moderator guidelines)

- [ ] `game.exe` points to `drive_c/Program Files/Hypergryph Launcher/Launcher.exe`, not `Endfield.exe` (explain that the official launcher is required for the parent-process check and updates);
- [ ] Uses a `win64` prefix and `$GAMEDIR`; no personal paths;
- [ ] No `winetricks`, no disabling of the Lutris runtime, and no pinned third-party Wine version in the public script (DW-Proton is documented in notes and managed by this repository's tooling);
- [ ] Download URL uses the official `https://launcher.hypergryph.com/...` domain and the correct `referer`;
- [ ] Tested on a real system through `endfield-cn dwproton install` + `endfield-cn install`, with a record in `docs/compatibility-matrix.md`;
- [ ] Notes mention installing DW-Proton first, restarting Lutris after Flatpak NVIDIA extension updates, and link to this repository;
- [ ] Credits state that the script is based on the international `arknights-endfield-launcher`.

## Updating the tested baseline

1. List new releases:
   ```bash
   ./scripts/endfield-cn dwproton list-remote --limit 10
   ```
2. Install a candidate explicitly (leaves existing runners untouched):
   ```bash
   ./scripts/endfield-cn dwproton install <tag> --target flatpak
   ./scripts/endfield-cn dwproton use <tag>
   ```
3. Run the smoke-test checklist in `docs/compatibility-matrix.md` and record results with `snapshot` / `logs`.
4. Update `DWPROTON_TESTED` and `DWPROTON_TESTED_SHA512` in `versions.env` (take the SHA-512 from the upstream `.sha512sum` and verify it).
5. Add a row to the compatibility matrix and update the status in both Chinese and English READMEs.
6. Run local validation and commit:
   ```bash
   python3 -m py_compile scripts/endfield-cn tests/test_cli.py
   python3 -m unittest discover -s tests -v
   ```
7. If the China launcher endpoint or install paths change, update together:
   - `installers/arknights-endfield-launcher-cn.yml`
   - `templates/installer-pinned.yml.tmpl`
   - `LAUNCHER_ENDPOINT` / path constants / tests in `scripts/endfield-cn`
   - `docs/compatibility-matrix.md` and `docs/compatibility-matrix.en.md`
   - The installer script on lutris.net.

## Notes

- Lock the verified version by default; `latest` is only for explicit testing and must not be submitted as the baseline.
- Keep historical DW-Proton versions for rollback; do not delete old runners automatically.
- Never commit the official installer, game files or DW-Proton binaries to this repository; record only versions, SHA-512 hashes and official URLs.
- Do not automate account login or bypass the official launcher validation.
