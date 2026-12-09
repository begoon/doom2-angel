# doom2-angel

Research notes on **ANGEL.EXE**, a 1997 DOS patcher built with "DoomKIT" that
rewrites `DOOM2.EXE` (Doom II v1.666, pirated build) to add demo-viewing tools,
including a small picture-in-picture window showing the **opponent's view** in
two-player games.

Status: the patch has been applied and run in DOSBox Staging 0.83.1 on macOS.
The opponent window appeared at the top right of the screen as expected.

## Contents

| Path | What it is |
|------|------------|
| `vendor/ANGEL.EXE` | The original patcher (7,027 bytes, dated 1997-10-16) |
| `vendor/ANGEL.WAD` | PWAD with the graphics the patched game draws (10,604 bytes, 1997-10-16) |
| `vendor/1_DDLS01.LMP` | A demo recorded with the patched game (249,458 bytes) |
| `patch.py` | Re-implementation of the ANGEL.EXE loader, to patch without DOS |

`DOOM2.EXE` and `DOOM2.WAD` are not included; you need your own copy.

| File | MD5 | SHA-256 |
|------|-----|---------|
| `ANGEL.EXE` | `da22bfd455161ab72d5896c34c3cf438` | `30729991a8d1d687e6794ff11d96fbae32d2a3b45441390d978879e4b337798b` |
| `ANGEL.WAD` | `fc00c2a8e618041bd517ba2685d3a3ca` | `ec7f6cf8bccb0c8f28b5bc5b622550e3075675e7fedf5aba24218287027f00d4` |
| `1_DDLS01.LMP` | `84753193d9948f8b0f84355533535989` | `58d4f903d5a695aa697460949d03a11eb2795f4c035dc1ba9818f77e4a6be53c` |

## Which DOOM2.EXE it needs

ANGEL.EXE patches only the **1.666 (Pirated)** build: 686,921 bytes, MD5
`b9c24975cb0c064a7c4f39c1d0b999ae`. Its banner says
`Compiled For UnOfficial 1.666`, and its loader compares the file length with
`0x000A7B49` (686,921), stopping with `Invalid File Length.` otherwise. It checks
only the size, not a checksum.

Known Doom II executables:

| Version | File date | Size (bytes) | MD5 |
|---------|-----------|--------------|-----|
| **1.666 (Pirated)** | 1994-08-25 | **686921** | `b9c24975cb0c064a7c4f39c1d0b999ae` |
| 1.666 | 1994-08-30 | 687001 | `22e3fc7854f030df977d26faf1e342be` |
| 1.7 | 1994-09-21 | 686993 | `ef9a1f197d56a174097a2af3ccdd7403` |
| 1.7a | | 686997 | `3de58b8f768e990856764df982ad5043` |
| 1.8 | | 709865 | `b2d429377b0912475f1770d0e03f632d` |
| 1.9 | | | `f006de4fd282ba61d7d0af41a993f9ba` |

The 1.9 row is the Final Doom `DOOM2.EXE` (SHA-1
`9269fa5c095715d926015cad3381a4218e4f2d7e`, CRC32 `12ee2811`), which also claims
to be version 1.9 despite significant differences from the Doom II one.

After patching, the 1.666 (Pirated) executable is still 686,921 bytes, differs
in 4,198 bytes, and has MD5 `75c9ae283d45009959c3be750262fb7d`.

## How to patch

The patch overwrites `DOOM2.EXE` in place, so always patch a copy.

### With Python (no DOS needed)

```sh
cp -R /path/to/DOOM2 ~/DOOM2-angel
python3 patch.py vendor/ANGEL.EXE ~/DOOM2-angel/doom2.exe
cp vendor/ANGEL.WAD vendor/1_DDLS01.LMP ~/DOOM2-angel/
```

`patch.py` repeats exactly what the ANGEL.EXE loader does (see
[How ANGEL.EXE patches](#how-angelexe-patches)). It is strict: it accepts only
the vendored ANGEL.EXE (MD5 `da22bfd455161ab72d5896c34c3cf438`) and only the
1.666 (Pirated) DOOM2.EXE (MD5 `b9c24975cb0c064a7c4f39c1d0b999ae`), and refuses
anything else, including an already-patched file. Its output is byte-for-byte
identical to the result of the original loader logic.

### With the original ANGEL.EXE (in DOS or DOSBox)

Put `ANGEL.EXE` next to the copy of `DOOM2.EXE` and run `ANGEL.EXE`. It prints
`Suxxessfully Patched.` on success. Run it only once: it checks only the file
size, so a second run would write its patches over an already-patched file.

## How to run with DOSBox

On macOS:

```sh
brew install dosbox-staging
cd ~/DOOM2-angel
dosbox -c "mount c ." -c "c:" -c "doom2 -file ANGEL.WAD -playdemo 1_DDLS01"
```

`ANGEL.WAD` must always be loaded with `-file`, because the patched executable
draws its graphics. To play instead of watching the demo, drop `-playdemo`.

The opponent window appears only at the two largest view sizes. If the view is
smaller, press `=` until it fills the width of the screen.

## Research

### ANGEL.EXE

A small 16-bit DOS program, not compressed. It holds three things:

- a 16-bit loader (entry `0155:0100`, file offset `0x1850`);
- two blocks of 32-bit code, Code1 and Code2, to be injected into DOOM2.EXE;
- a patch table of 33 records and the strings `DOOM2.EXE`, `doomkit.cfg`,
  `-=<< DoomKIT >>=-`, `Compiled For UnOfficial 1.666`, `Suxxessfully Patched.`,
  `I/O error.`, `Invalid File Length.`.

### How ANGEL.EXE patches

The loader:

1. Opens `DOOM2.EXE` and seeks to its end to get the length. If the length is
   not `0x000A7B49` it prints `Invalid File Length.` and exits.
2. Writes Code1: `0xCD8` bytes from ANGEL.EXE file offset `0x200` to DOOM2.EXE
   file offset `0x80A64`.
3. Writes Code2: `0x861` bytes from ANGEL.EXE file offset `0xEE0` to DOOM2.EXE
   file offset `0x81A34`.
4. Walks the patch table at ANGEL.EXE file offset `0x1A07`–`0x1B73`. Each
   record is `dword file offset, word length, bytes`. There are 33 records.

Both code areas are all zeros (unused padding) in the original executable.

Of the 33 records:

- 25 replace instructions with `call`/`jmp` into Code1 or Code2. Where a hook
  returns to the game, it continues to the same address the original instruction
  pointed to. For example, the call at `0x5939A` originally goes to `0x55F24`,
  and the injected routine ends by calling `0x55F24`.
- The others change single bytes, NOP out instructions, or rewrite short
  sequences in place.
- The byte at `0x5D89D` changes from `0x6A` (106, the 1.666 demo version) to
  `0x6E` (110). The demo `1_DDLS01.LMP` starts with `0x6E`.

For mapping call targets: in the injected code, relative targets resolve to
DOOM2.EXE file offsets with a constant shift of `0x1000`.

### Features added to Doom II

Most features are aimed at two-player deathmatch and at watching demos of it.
They are switched by keys (see [Keys](#keys)) and by bits of an options word
(see [Options word](#options-word)).

| Feature | Option bit | Key |
|---------|------------|-----|
| Opponent view window, top right | `0x0001` | `]` |
| Two-player overlay (opponent health, respawn hint) | `0x0002` | `[` |
| Opponent window all the time | `0x0004` | `` ` `` |
| Opponent window while the opponent is dead ("RED WINDOW MODE") | `0x0008` | `L` |
| Light flicker ("FLICER") | `0x0010` | `K` |
| BFG muffler | `0x0020` | `\` |
| Crosshair (`AIM`) | `0x0040`, `0x0080` | `G` |
| Opponent direction marker | `0x0100` | `V` |
| Respawn hint as a "SECTOR n" message instead of a number | `0x0200` | `'` |
| Opponent health as an "ENEMY HEALTH IS n%" message instead of a number | `0x0400` | `;` |
| Health of all other players in 3–4 player games | `0x0800` | none |
| Demo tools: progress bar, time counter, `GOTO`, demo keys | `0x1000` | none |

The keys below were decoded from the injected code but not all of them have
been tried in the game yet.

### Keys

The patched game checks every key press against a table of 12 hotkeys
(dispatch table at DOOM2.EXE file offset `0x81D6B`, 12 entries of
`key byte, dword handler offset`). The key codes are filled in at start-up from
the settings block, so `doomkit.cfg` can rebind them. Hotkeys are ignored while
a chat message is typed: after `T` until `Enter`.

| Key | Action | Default |
|-----|--------|---------|
| `]` | Opponent view window | on |
| `` ` `` | Opponent window all the time, not only around the opponent's death | off |
| `L` | Opponent window while the opponent is dead. Shows `RED WINDOW MODE ON/OFF` | on |
| `[` | Two-player overlay: the opponent's health and the respawn hint | on |
| `'` | Respawn hint when the opponent dies: which deathmatch start they will respawn at. Off: a big number on screen for 104 tics (about 3 s). On: a `SECTOR n` message | number |
| `;` | Opponent's health (the other *player*, not a monster). Off: a number on screen. On: an `ENEMY HEALTH IS n%` message whenever it changes | number |
| `V` | Opponent direction marker. In your field of view: `PD` above and `PU` below the opponent's screen column. Outside it: `LEFT` at the bottom left or `RIGHT` at the bottom right | off |
| `G` | Crosshair, cycling off → hitscan weapons only (fist, pistol, shotgun, chaingun, super shotgun) → all weapons → off | off |
| `K` | Light flicker. Shows `FLICER ON/OFF` | on |
| `\` | BFG muffler. Shows `BFG MUFFLER ON/OFF`. With the BFG selected, it adds Use presses to the tics after Fire; the purpose is not clear from the code | off |
| `C` | Movement macro: only when standing still, runs backward for 16 tics, then forward for 28 tics | action |
| Right `Ctrl` | Switch the displayed player to the next player in the game | action |

Demo keys. They work only while a demo is playing and the demo tools option
(`0x1000`) is on. With demo tools on, the progress bar (`LMPBAR`, `LMPBARP`)
and a time counter in seconds are drawn too.

| Input | Action |
|-------|--------|
| Hold `,` | Fast-forward |
| Hold `.` | Slow motion: the game advances one tic in three |
| `/` | Freeze until `/` is pressed again |
| `T`, `GOTO 120`, `Enter` | Fast-forward to second 120 of the demo. Seeking backwards is not possible and prints `WRONG SEEK` |

### Options word

The options word holds one bit per feature (table above). Its default is
`0x101B`: opponent window, two-player overlay, window while the opponent is
dead, light flicker and demo tools on; everything else off.

### doomkit.cfg

At start-up the patched game reads `doomkit.cfg` from the current directory and
prints `I_DoomKit: Config Used.`. It must be exactly 17 bytes: if the file is
missing, shorter or longer, it prints `I_DoomKit: Using Defaults.`. The file is
raw binary, not text:

| Offset | Size | Content | Default |
|--------|------|---------|---------|
| 0 | 2 | Options word, little-endian | `1B 10` (`0x101B`) |
| 2 | 12 | Hotkeys: G, V, \\, C, ', ;, [, ], K, right Ctrl, \`, L | `67 76 5C 63 27 3B 5B 5D 6B 9D 60 6C` |
| 14 | 3 | Demo keys: slow motion, fast-forward, freeze | `2E 2C 2F` (`.` `,` `/`) |

Key codes are Doom key codes: lowercase ASCII for letters and symbols, `0x9D`
for right Ctrl. To make a file with the defaults:

```sh
printf '\x1b\x10gv\\c'"'"';[]k\x9d`l.,/' > doomkit.cfg
```

### The opponent view window

One injected routine (Code1, reached from the hook at `0x5939A`) runs on every
frame while the screen is drawn. It:

1. Picks the other player: with the displayed player `p` (0 or 1), it uses
   `players[1 - p]` (`player_t` is `0x118` bytes).
2. Draws the `RAMKA` graphic ("frame" in Russian) at x=318, y=39 as the border.
3. Sets the view size to 2 (64 × 32 pixels) and recalculates the view.
4. Moves the view window to x=253, y=3, the top-right corner of the 320×200
   screen.
5. Renders the scene from that player's position.
6. Restores the normal view size and view.

A second routine (Code2, reached from the hook at `0x719D1`) replaces Doom's
view-size recalculation when exactly two players are in the game. It keeps two
cached copies (two `0x450C`-byte buffers) of the renderer's angle-to-column
tables, one for each view size, and swaps them instead of recomputing them twice
every frame.

Conditions for the window:

- exactly 2 players in the game;
- view size 10 or 11 (full width with status bar, or full screen);
- the game is not paused;
- option bit `0x0001` (key `]`, on by default).

With the default options the window is not on all the time:

- **While the opponent is dead** (bit `0x0008`, key `L`, on), it shows the view from
  where they will respawn. It reads Doom's random table one step ahead of the
  current index (`rndtable[prndindex + 1]`) to predict which deathmatch start the
  game will pick, and raises the camera to eye level there.
- **After they respawn**, it stays for 48 more frames, then disappears.
- **Always on**: bit `0x0004` (key `` ` ``, off by default) shows the opponent's
  view all the time.

The prediction of the respawn spot is a reading of the code and has not been
checked frame by frame.

### ANGEL.WAD

A PWAD with 8 lumps, all graphics used by the patched executable:

| Lump | Size | Use |
|------|------|-----|
| `AIM` | 231 | Crosshair (key `G`) |
| `LEFT` | 378 | Direction marker: opponent is off-screen to the left (key `V`) |
| `RIGHT` | 378 | Direction marker: opponent is off-screen to the right (key `V`) |
| `PD` | 207 | Direction marker: pointer down, drawn above the opponent (key `V`) |
| `PU` | 207 | Direction marker: pointer up, drawn below the opponent (key `V`) |
| `RAMKA` | 1276 | Frame around the opponent window ("ramka" is Russian for "frame") |
| `LMPBAR` | 7048 | Demo progress bar |
| `LMPBARP` | 712 | Progress bar marker |

The Russian lump name suggests the author was Russian-speaking.

### 1_DDLS01.LMP

A Doom II demo recorded with the patched game. Header (13 bytes):

| Byte | Value | Meaning |
|------|-------|---------|
| 0 | `0x6E` (110) | Demo version written by the patched executable |
| 1 | 4 | Skill: Nightmare |
| 2 | 1 | Episode 1 |
| 3 | 1 | Map 1 |
| 4 | 1 | Deathmatch |
| 5 | 0 | No respawn |
| 6 | 0 | Not fast |
| 7 | 6 | No monsters (any non-zero value) |
| 8 | 1 | Console player |
| 9–12 | 1, 1, 0, 0 | Players 1 and 2 in game |

The data repeats every 10 bytes, which fits 5 bytes per player per tic rather
than the usual 4, consistent with the changed format of version 110. The file
does not end with Doom's usual `0x80` end marker, and its exact layout has not
been fully confirmed. The patched code chooses between 4 and 5 bytes per tic by
checking a header byte against `0x6E` when it measures demo length for the
progress bar. The file's timestamp (2097-07-11) is bogus.

### Method

- Strings and headers read directly from the files.
- The injected code disassembled with Capstone as 32-bit x86, based at its
  DOOM2.EXE file offsets.
- Every patch site compared against the original DOOM2.EXE (pirated 1.666) to
  confirm the bytes being replaced are sensible instructions and that the hooks
  return to the original targets.
- The patched executable run in DOSBox Staging 0.83.1, where the opponent window
  was seen on screen.
