# doom2-angel

Research notes on **ANGEL.EXE**, a 1997 DOS patcher built with "DoomKIT" that
rewrites `DOOM2.EXE` (Doom II v1.666, pirated build) to add demo-viewing tools,
including a small picture-in-picture window showing the **opponent's view** in
two-player games.

![Patched Doom II playing the demo 1_DDLS01.LMP: the framed window at the top right shows the opponent's view](docs/opponent-view.png)

*The patched game playing `1_DDLS01.LMP` in DOSBox Staging, with the opponent
window set to always on. The framed window at the top right is the scene from
the opponent's position, rendered by Doom at 64 × 32. The numbers come from the
two-player overlay: under the window are the frag counts, yours on the left (4,
the same as FRAG on the status bar) and the opponent's on the right (2); the
large number at the top left is the opponent's health (102).*

**The author of the patch is unknown.** None of the files contain a name,
copyright line or credits: ANGEL.EXE identifies itself only as "DoomKIT", and the
only text in ANGEL.WAD is the default stamp of the DeuTex tool. The Russian name
of one graphic (`RAMKA`, "frame") suggests a Russian-speaking author. If you know
who wrote it, please open an issue.

The author most likely did all of this without Doom's source code. The files are
dated October 1997, two months before id Software released the source, and that
release was for version 1.10, not 1.666. Every function and variable the patch
uses had to be found by disassembling the compiled `DOOM2.EXE`, and the new code
was written by hand in assembly (see
[Made without Doom's source code](#made-without-dooms-source-code)).

Status: the patch has been applied and run in DOSBox Staging 0.83.1 on macOS.
The opponent window appeared at the top right of the screen as expected.

## About the patch

### What it does

ANGEL turns Doom II into a tool for two-player deathmatch, both for playing it
and for watching recorded demos of it. Everything is drawn by the game itself,
on the normal 320 × 200 screen:

- **Opponent view.** A small framed window in the top-right corner shows the
  scene through the other player's eyes. By default it appears when the opponent
  dies, showing the spot where they are about to respawn (predicted from Doom's
  random number table), and stays a moment after they respawn. A key makes it
  permanent.
- **Information about the opponent.** Their health, as a number or as an
  `ENEMY HEALTH IS n%` message; which deathmatch start they will respawn at; and
  a marker showing where they are relative to your view, with arrows when they
  are off-screen.
- **Small gameplay aids.** A crosshair (for hitscan weapons only, or for all
  weapons), a quick 180° turn ("FLICER"), a "BFG muffler", a run-up macro, a sound
  alert when the opponent comes into sight, and a key to switch the view to the
  other player.
- **Demo tools.** A progress bar and a time counter while a demo plays,
  fast-forward, slow motion, freeze, and seeking forward to a given second by
  typing `GOTO <seconds>`.
- **Settings.** Every feature has a hotkey and a bit in an options word; both
  can be changed with a 17-byte `doomkit.cfg` file.

See [Keys](#keys) for the full list.

### How it works

- **It patches the executable, not the game data.** ANGEL.EXE is a small DOS
  program that rewrites `DOOM2.EXE` in place: it writes 5.4 KB of new 32-bit code
  into the file, redirects 22 places in Doom's code to it with `call` and `jmp`
  instructions, and makes 11 small byte edits. It works only on one exact build, Doom II 1.666 (the
  "pirated" build, 686,921 bytes), because every address is hard-coded.
  `ANGEL.WAD` supplies the extra graphics (frame, crosshair, arrows, progress
  bar).
- **It hides its code in padding.** The new code goes into unused zero bytes at
  the ends of two memory pages of the executable, which the DOS/4GW extender
  loads anyway. The file does not grow and no Doom code or data is overwritten.
  The code is split into two blocks because neither gap is big enough for all of
  it.
- **It is position-independent.** The loader never relocates the new code, so it
  finds its own address with `call $+5; pop esi`, finds Doom's data by borrowing
  a pointer from Doom's own code that the loader has already relocated, and uses
  only relative calls.
- **It reuses Doom's renderer.** The opponent window is not a scaled-down copy of
  the screen. Each frame, the patch switches Doom's view size to a tiny 64 × 32
  setting that the menu cannot reach, lets Doom recompute its projection, renders
  the scene again from the opponent's position, and switches back. To keep this
  fast it caches the expensive angle tables for both view sizes.
- **It hooks Doom's own routines** for building tic commands, handling key
  presses, drawing the screen, changing the view size, the timer, and recording
  and playing back demos. Demos it records use version 110 and store the full
  16-bit turning angle (5 bytes per tic instead of 4); it still plays normal 1.666
  demos. It also removes the "This version of DOOM has been modified" banner and
  its key wait, so `-file ANGEL.WAD` starts straight away.
- **It was made without Doom's source code.** The files are dated October 1997,
  two months before id Software released the source, and the code is
  hand-written assembly. The author found every function and variable by
  disassembling the Watcom-compiled executable.

The details and evidence for all of this are in [Research](#research).

## Contents

| Path | What it is |
|------|------------|
| `vendor/ANGEL.EXE` | The original patcher (7,027 bytes, dated 1997-10-16) |
| `vendor/ANGEL.WAD` | PWAD with the graphics the patched game draws (10,604 bytes, 1997-10-16) |
| `vendor/1_DDLS01.LMP` | A demo recorded with the patched game (249,458 bytes) |
| `patch.py` | Re-implementation of the ANGEL.EXE loader, to patch without DOS |
| `tools/disasm.py` | Annotated disassembler for the injected code, with Doom names |
| `disasm/angel.lst` | Its output: every injected instruction and every patch record |

`DOOM2.EXE` and `DOOM2.WAD` are not included; you need your own copy.

The files in `vendor/` are not mine. ANGEL.EXE, ANGEL.WAD and 1_DDLS01.LMP were
made by an unknown author around 1997 and circulated freely without a licence.
They are kept here unchanged for preservation and research. If you are the
author, please get in touch.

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

Known Doom II executables (from the Doom Wiki's
[DOOM2.EXE](https://doomwiki.org/wiki/DOOM2.EXE) page):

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

- 22 replace instructions with `call`/`jmp` into Code1 or Code2. Where a hook
  returns to the game, it continues to the same address the original instruction
  pointed to. For example, the call at `0x5939A` originally goes to `0x55F24`,
  and the injected routine ends by calling `0x55F24`.
- 11 change single bytes, NOP out instructions, or rewrite short sequences in
  place. One of them is in Doom's data, not its code.
- The byte at `0x5D89D` changes from `0x6A` (106, the 1.666 demo version) to
  `0x6E` (110). The demo `1_DDLS01.LMP` starts with `0x6E`.

Every record is listed, with the Doom function it lands in, in
[Hooks into Doom](#hooks-into-doom).

For mapping call targets to file offsets: calls between Doom's code and Code1
need no shift, but calls that cross between Code2 and the rest are off by
`0x1000`, because Code2 lives in a different LE object (see
[Where the code lives](#where-the-code-lives)).

### Where the code lives

The patch adds no bytes to DOOM2.EXE and overwrites no Doom code or data. Both
code blocks go into zero padding at the ends of memory pages that the DOS
extender loads anyway.

DOOM2.EXE is a 16-bit DOS/4GW extender with a 32-bit LE program appended at file
offset `0x25214` (the LE header itself is at `0x27ACC`). The LE program has three
objects (segments), each stored in the file as whole 4 KB pages, and the page
map is sequential:

| Object | Contents | Real size | Space in file | File range |
|--------|----------|-----------|---------------|------------|
| 1 | Doom's 32-bit code | `0x4102E` | 66 pages (`0x42000`) | `0x3FA14`–`0x81A14` |
| 2 | A tiny 16-bit helper | `0x19` | 1 page (`0x1000`) | `0x81A14`–`0x82A14` |
| 3 | Doom's data | `0x85A70` | 38 pages, the last one short (`0x135` bytes) | `0x82A14`–`0xA7B49` (end of file) |

- **Code1** (3,288 bytes) is written at `0x80A64`. Doom's code ends at `0x80A42`
  with a `ret`, so Code1 starts `0x22` bytes later, in the zero padding of
  object 1's last page, and ends at `0x8173C`, before the page does.
- **Code2** (2,145 bytes) is written at `0x81A34`: `0x20` bytes into object 2's
  only page, just past the helper's `0x19` bytes, also in padding. It ends at
  `0x82295`.

DOS/4GW loads whole pages into memory, so the padding is loaded too, even though
the object's official size says it is unused. That is why the file stays at
exactly 686,921 bytes, why the patcher checks that exact size, and why
`patch.py` refuses to write unless both areas are all zeros.

#### Why two blocks

The code does not fit into one gap. The patch is 5,433 bytes (`0xCD8 + 0x861`),
and no single gap is that big:

| Gap | Free | Used by | Left |
|-----|------|---------|------|
| End of object 1, `0x80A42`–`0x81A14` | `0xFD2` = 4,050 bytes | Code1, 3,288 bytes | 728 bytes |
| Object 2 page after the helper, to `0x82A14` | `0xFE7` = 4,071 bytes | Code2, 2,145 bytes | 1,919 bytes |
| End of object 3 | none | | |

Object 3 is the last thing in the file and its last page is stored short, so it
has no padding to use; adding bytes there would grow the file. The author put
roughly the first 60% of the code into object 1 and the rest, together with the
data block (options word, keys, strings, cached graphics pointers), into object
2. About 2.6 KB of space is still free.

#### Running from an unknown address

The DOS/4GW loader applies relocations only to Doom's own code, so the injected
code does not know where it is in memory or where Doom's variables are. It solves
this three ways:

1. **It finds itself.** Code1 starts with `call $+5; pop esi`, which gets the
   current instruction address. Its data block is a fixed `0x1FD0` bytes after
   Code1's start, which is where Code2 begins in memory.
2. **It borrows a pointer Doom already has.** It reads the dword `0x30` bytes
   before Code1. That is the operand of a `mov edx, …` in Doom's last function,
   with a fixup to object 3 + `0x1F79C` (it is at object 1 + `0x41020`). By the
   time the game runs, the loader has relocated it, so subtracting `0x1F79C`
   gives the real base of Doom's data object. All of Doom's variables (the
   player array, the displayed player, the view size, the random index) are
   reached from that base.
3. **It uses only relative calls.** The hooks and the calls back into Doom are
   relative `E8`/`E9` instructions, so they work anywhere, provided the distances
   between the pieces are right.

That last condition has one risky assumption. Code2 is in a different object,
so its distance from Doom's code depends on where DOS/4GW places object 2 in
memory, not on its linked address (objects 1 and 2 are linked `0x50000` apart).
The hook offsets show the author assumed object 2 is loaded one page after the
end of object 1's pages, `0x43000` bytes after the start of object 1. That
matches how DOS/4GW behaves in practice, not anything the format guarantees, and
it held in DOSBox Staging.

### Written by hand in assembly

Doom was compiled with Watcom C. The injected blocks are almost certainly
hand-written x86 assembly, most likely put through an assembler such as TASM
rather than typed as raw bytes. The evidence:

- **No compiler-style function setup.** There are no stack frames. Almost
  every routine starts with `pushal`, calls a shared helper that loads `esi`
  (Doom's data base) and `edi` (the patch's data block), and ends with `popal`.
- **Private calling conventions.**
  - The carry flag is used as an argument: `stc` or `clc` right before
    `call 0x814FB` selects between two modes of the number-drawing routine.
  - One routine checks for a magic value `0x6368636C` (bytes `lchc`) at a fixed
    position on the stack and changes its behaviour when it is there.
  - Registers keep a meaning across routines: `ecx` = the opponent, `edx` = the
    displayed player, `edi` = the data block, `esi` = Doom's data base.
- **Assembly idioms.** `or eax,eax` to test for zero, `xchg` to swap and read in
  one step, `rep movsd` to copy the cached view tables, `call $+5; pop` to find
  itself, and a jump table of relative offsets for the hotkeys.
- **A slip a compiler would not make.** At `0x81F88`,
  `test byte ptr [edi+0x31], 0` always sets the zero flag, so the jump after it
  can never be taken; it looks like a typo for `cmp`. It is the latch of the
  "FLICER" quick turn (key `K`), which therefore fires on every tic instead of
  once per press.
- **Floating point in a fixed-point game.** The direction marker uses x87
  instructions (`fild`, `fidiv`, `fptan`, `fimul`) directly, while Doom does all
  its maths in fixed point.
- **The loader is classic DOS assembly too:** `int 21h` calls and `$`-terminated
  strings printed with function `09h`.

Calls into Doom's own functions follow Watcom's register calling convention,
with arguments in `eax`, `edx`, `ebx`, `ecx` in that order. For example, the
frame is drawn with x=318 in `eax`, y=39 in `edx`, the screen number in `ebx`
and the graphic in `ecx`, which matches Doom's
`V_DrawPatchDirect(x, y, screen, patch)`.

"DoomKIT" and the loader's `Code1 [0000 bytes]`, `Code2`, `Hooks [00]` report
suggest a reusable kit that assembled the blocks and built the patch table, but
the code itself was written instruction by instruction.

### Made without Doom's source code

ANGEL.EXE and ANGEL.WAD are dated 1997-10-16. id Software released the Doom
source code (Linux Doom 1.10) on 1997-12-23, about two months later, and that
source was for version 1.10, not 1.666, so it would not have given these
addresses anyway. The author had to find every function and variable the patch
uses (the player array, displayed player, view size and window, renderer
entry, key events, tic commands, random table index) by disassembling the
Watcom-compiled DOOM2.EXE.

They had some public groundwork: the WAD and demo formats and much of the game
logic were documented by fans in 1994 ("The Unofficial Doom Specs"), and
DeHackEd had already mapped the data tables inside the executables, including
1.666. The new mechanisms (picture-in-picture by caching two sets of view
tables, and predicting the respawn spot from the random table) are the author's
own work.

File dates are easy to change, so the date order cannot be proved. The demo
version the patch uses, 110, equals the version number of the later source
release, but it is also simply the next number after 1.9 (109).

### Features added to Doom II

Most features are aimed at two-player deathmatch and at watching demos of it.
They are switched by keys (see [Keys](#keys)) and by bits of an options word
(see [Options word](#options-word)).

| Feature | Option bit | Key |
|---------|------------|-----|
| Opponent view window, top right | `0x0001` | `]` |
| Two-player overlay (frag counts, opponent health, respawn hint) | `0x0002` | `[` |
| Opponent window all the time | `0x0004` | `` ` `` |
| Opponent window while the opponent is dead, with a red frame ("RED WINDOW MODE") | `0x0008` | `L` |
| Quick 180° turn on the strafe key ("FLICER"), not light flicker | `0x0010` | `K` |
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
| `L` | Opponent window while the opponent is dead. Shows `RED WINDOW MODE ON/OFF`. While the opponent is dead the `RAMKA` frame is drawn with a colour shift of `0xB5`, which moves its greys into the palette's reds, so the frame turns red | on |
| `[` | Two-player overlay: both players' frag counts, the opponent's health, the respawn hint, and a sight alert (Doom's `tink` sound, `sfx` 0x57, when the opponent comes into sight after being out of sight for at least 89 frames; checked with Doom's `P_CheckSight` every tic). In deathmatch, your frags are drawn at x=256 and the opponent's at x=304, in the status bar's big red digits, just under the opponent window (y=39) or at the top of the screen (y=8) when the window is hidden. Frags are counted the way the status bar counts them: kills of the other player minus suicides | on |
| `'` | Respawn hint when the opponent dies: which deathmatch start they will respawn at. Off: a big number on screen for 104 tics (about 3 s). On: a `SECTOR n` message | number |
| `;` | Opponent's health (the other *player*, not a monster). Off: a number on screen. On: an `ENEMY HEALTH IS n%` message whenever it changes | number |
| `V` | Opponent direction marker. In your field of view: `PD` above and `PU` below the opponent's screen column. Outside it: `LEFT` at the bottom left or `RIGHT` at the bottom right | off |
| `G` | Crosshair, cycling off → hitscan weapons only (fist, pistol, shotgun, chaingun, super shotgun) → all weapons → off | off |
| `K` | "FLICER", a quick 180° turn, not light flicker. Shows `FLICER ON/OFF`. When the strafe key is held, a hook in `G_BuildTiccmd` flips bit 12 of the mouse's horizontal movement (`mousex`) and clears Doom's strafe flag, so `mousex` is used for turning instead: `angleturn -= mousex << 3`, and `0x1000 << 3` is `0x8000`, half a circle. A latch was meant to make this happen once per press, but it never engages because of the `test byte [edi+0x31], 0` slip (see [Written by hand in assembly](#written-by-hand-in-assembly)). Read literally, the code turns the player 180° on every tic while strafe is held, and strafing does not work while the option is on. This is a reading of the code and has not been tried in the game | on |
| `\` | BFG muffler. Shows `BFG MUFFLER ON/OFF`. With the BFG selected, it adds Use presses to the tics after Fire; the purpose is not clear from the code | off |
| `C` | Run-up macro, most likely for crossing gaps: runs backward for 16 tics, then forward for 28 tics (see [The run-up macro](#the-run-up-macro-key-c)) | action |
| Right `Ctrl` | Switch the displayed player to the next player in the game | action |

#### The run-up macro (key `C`)

Doom has no jump, so the only way to cross a gap is to run off the edge fast
enough to fly over it. Starting at the edge from a standstill gives only a slow
step off. The `C` macro takes a run-up automatically.

The code (routine `0x80A82`, hooked into Doom's tic-command builder) works like
this:

- `C` starts two counters, 16 tics backward and then 28 tics forward, unless a
  macro is already running.
- On every tic where the player presses no movement key, it overrides the tic
  command: run speed backward (−50) for the first 16 tics, then run speed
  forward (+50) for the next 28. Pressing a movement key takes over and pauses
  the macro until the keys are released.
- It acts only in live play. In demo playback the recorded commands are used.

Simulating Doom's movement (thrust `forwardmove × 2048` per tic, friction
`0xE800/0x10000` per tic) gives:

| Moment | Position from start | Speed |
|--------|---------------------|-------|
| End of the backward phase (tic 16) | 139 units back | 13.2 units/tic backward |
| Furthest back | about 168 units back | 0 |
| Back at the starting point (tic 41) | 0 | 14.1 units/tic forward (85% of the maximum 16.7) |
| End of the forward phase (tic 44) | 57 units ahead | 14.8 units/tic forward |
| Coasting to a stop | about 180 units ahead | 0 |

The timing makes the player pass the starting point at nearly full running speed
and keep accelerating for 3 more tics, which is what is needed to launch off a
ledge. The purpose is inferred from this; the macro has not been tried in the
game.

One quirk: the backward command is written as one 16-bit value, `0xFFCE`. That
sets the forward move to −50 (`0xCE`) and also the side move to −1 (`0xFF`), a
tiny strafe left of about 5 units over the backward phase. It looks like a side
effect of writing both bytes at once rather than something intended.

To try it: start a game without `-playdemo`, stand at the edge of a ledge facing
the gap, release all keys and press `C`.

#### Demo keys

Demo keys work only while a demo is playing and the demo tools option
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
dead, the "FLICER" quick turn and demo tools on; everything else off.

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

The patch does not shrink a finished picture. It makes Doom render the scene a
second time, directly at 64 × 32 pixels, through Doom's own view-size mechanism
(the same one the `-` and `=` keys use).

One injected routine (Code1 at `0x80C31`, reached from the hook at `0x5939A`)
runs on every frame while the screen is drawn. The Doom function names below are
matches against Doom's later-released source; the 1.666 executable has no
symbols.

1. Picks the other player: with the displayed player `p` (0 or 1), it uses
   `players[1 - p]` (`player_t` is `0x118` bytes).
2. Draws the `RAMKA` graphic ("frame" in Russian) at x=318, y=39 as the border,
   with Doom's `V_DrawPatchDirect`, which draws straight into video memory.
3. Saves Doom's view-size setting (`setblocks`, 10 or 11 during play) and sets
   it to 2. The menu never goes below 3, so this size is normally unreachable.
   Doom's formula gives a view 2 × 32 = 64 pixels wide and 32 pixels high.
4. Calls Doom's view-size recalculation (`R_ExecuteSetViewSize`, `0x71884`).
   That recomputes the scaling factors: the screen centre, the projection, the
   per-row and per-column distance and scale tables, and the lighting tables,
   all for a 64 × 32 view. Doom's projection scales with the view width, so the
   small view keeps the normal 90° field of view.
5. Restores `setblocks` and writes 253 and 3 into Doom's `viewwindowx` and
   `viewwindowy`, which places the window in the top-right corner of the
   320 × 200 screen.
6. Calls Doom's normal render routine (`R_RenderPlayerView`, `0x71DC4`) with
   the opponent's player record, so the whole engine runs for them: BSP walk,
   walls, floors and ceilings, sprites.
7. Calls the view-size recalculation again, so the main view is correct when the
   next frame is rendered.

The two globals in step 5 are confirmed as `viewwindowx` and `viewwindowy`:
`D_Display` uses the first to centre the pause graphic over the view. How the
DOS renderer's column drawers use them was not traced, but the window does
appear at the top right in the game.

The recalculation normally runs only when the player changes the screen size,
and it is slow, partly because it rebuilds the angle-to-column tables with long
loops. A second routine (Code2 at `0x8206D`, reached from the hook at
`0x719D1` inside the recalculation) replaces that table rebuild when exactly two
players are in the game. It keeps two cached copies (two `0x450C`-byte buffers)
of the tables, one for the full view and one for 64 × 32, and copies the right
one back instead of recomputing. The rest of the recalculation still runs twice
per frame.

The second render is cheap in pixels (64 × 32 is about 3% of 320 × 200), but
Doom still walks the map tree and sorts sprites a second time from the
opponent's position, and that is the main extra cost.

Conditions for the window:

- exactly 2 players in the game;
- view size 10 or 11 (full width with status bar, or full screen);
- the game is in a level (`gamestate` is `GS_LEVEL`, not the intermission,
  finale or title screen);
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

The data repeats every 10 bytes: 5 bytes per player per tic rather than the
usual 4. The disassembly explains why. The patched `G_WriteDemoTiccmd` stores the
full 16-bit turning angle (`angleturn`) instead of only its high byte, and the
patched demo reader in `G_Ticker` reads it back for version 110 demos. Normal
version 106 demos still play. The file does not end with Doom's usual `0x80` end
marker, and its exact layout has not been fully confirmed. The file's timestamp
(2097-07-11) is bogus.

### Disassembly

[`disasm/angel.lst`](disasm/angel.lst) is a full, annotated listing of both
injected blocks, about 1,800 lines. It is generated from `vendor/ANGEL.EXE`
alone, so no Doom file is needed to rebuild it:

```sh
pip install capstone
python3 tools/disasm.py vendor/ANGEL.EXE > disasm/angel.lst
```

The listing has:

- the 33 patch records, each with the Doom function it lands in and what it
  changes;
- Code1 and Code2 disassembled at the addresses they run at, with a header at
  every hook entry saying which Doom call site jumps there;
- calls into Doom resolved to function names (`V_DrawPatchDirect`,
  `R_RenderPlayerView`, `P_CheckSight`, `S_StartSound`, `Z_Malloc` and so on);
- `[esi+X]` operands resolved to Doom variables (`players[]`, `displayplayer`,
  `gamestate`, `setblocks`, `viewwindowx`, `demo_p`, `prndindex` and so on) and
  `[edi+X]` operands to fields of the patch's own data block;
- the data block decoded: options, hotkeys, state bytes, the strings and the
  hotkey dispatch table.

Addresses are written as `C:xxxxx`, an offset in Doom's code object (DOOM2.EXE
file offset = `C + 0x3FA14`), and `D:xxxxx`, an offset in Doom's data object,
which is what Doom's own absolute operands hold. Code1 runs at `C:41050`. Code2
runs at `C:43020`, one page after where its file offset would put it (see
[Running from an unknown address](#running-from-an-unknown-address)).

#### Where the Doom names come from

DOOM2.EXE has no symbol table. In the compiled code a call into Doom is only an
address, such as `call 0x356A0`, and a variable is only an offset. The names in
the listing are labels attached here by recognising what each function does.
They are the names used in Doom's source code, which id Software released in
December 1997. The functions were matched in four ways:

- **Error and debug strings.** Many Doom functions print messages that name
  them or are easy to find in the source. `Z_Malloc: failed on allocation of %i
  bytes` is used by only one function, so that function is `Z_Malloc`. The same
  works for `W_GetNumForName: %s not found!`, `R_InitTextures: bad texture
  directory`, `Demo is from a different game version!` and others.
- **Call structure.** Once a few functions are known, their neighbours follow.
  `D_Display` is the function that calls `M_Drawer` and then `I_FinishUpdate` at
  its end. `G_DoPlayDemo` is the one that checks the demo version byte and uses
  the "different game version" string.
- **Behaviour against the source.** The constants and the order of operations
  match the C code. `P_Random` advances `prndindex` and reads
  `rndtable[prndindex & 0xFF]`. `V_DrawPatchDirect` loops over a patch's columns.
  `R_ExecuteSetViewSize` computes the view width as `setblocks * 32`.
- **Data layout.** Variables are named from how the code uses them. `players[]`
  is an array indexed in steps of `0x118` bytes, the size of `player_t` in the
  source. `gamestate` is compared with 0 (`GS_LEVEL`) before the level is drawn.

An example: the drawing routine the patch calls at `C:356A0`. It starts like
this:

```
C:356AE  movsx eax, word [ecx+6]   ; patch->topoffset
C:356B2  sub   edx, eax            ; y -= topoffset
C:356B4  movsx eax, word [ecx+4]   ; patch->leftoffset
C:356BC  sub   ecx, eax            ; x -= leftoffset
C:356C2  test  ecx, ecx  / jl  bad ; x < 0
C:356CF  cmp   eax, 320  / jg  bad ; x + width > SCREENWIDTH
C:356D6  test  edx, edx  / jl  bad ; y < 0
C:356E4  cmp   eax, 200  / jg  bad ; y + height > SCREENHEIGHT
C:356EB  cmp   ebx, 4    / jbe ok  ; scrn <= 4
C:356F0  push  D:23730             ; "Bad V_DrawPatchDirect" -> I_Error
```

and the C source has the same check, line for line:

```c
y -= SHORT(patch->topoffset);
x -= SHORT(patch->leftoffset);
#ifdef RANGECHECK
if (x<0 || x+SHORT(patch->width) > SCREENWIDTH || y<0
    || y+SHORT(patch->height) > SCREENHEIGHT || (unsigned)scrn>4)
    I_Error ("Bad V_DrawPatchDirect");
#endif
```

The arguments fit too: Watcom passes x in `eax`, y in `edx`, the screen in
`ebx` and the graphic in `ecx`, matching `(x, y, scrn, patch)`.

This name was first written down as `V_DrawPatch`, and the mistake shows why a
string is only an anchor. Doom has three near-identical patch drawers, and
DOOM2.EXE has `Bad V_DrawPatch` as well as `Bad V_DrawPatchDirect`. Following
which code pushes which string settles it. `Bad V_DrawPatch` (`D:23720`) is used
by `C:35420`, which has 64 callers and is the real `V_DrawPatch`, and by
`C:35560`, which has one caller and is `V_DrawPatchFlipped`. `C:356A0` pushes
`Bad V_DrawPatchDirect` (`D:23730`). The rest of its code agrees: it writes
`1 << (x & 3)` to port `0x3C5`, the VGA plane mask, so it draws straight into
planar video memory instead of into Doom's screen buffer. The released source
keeps that DOS code commented out inside `V_DrawPatchDirect`
(`outp (SC_INDEX+1,1<<(x&3))`).

Range checks like this one were left on in the DOS builds, but many functions
have no string at all. Those were named from their callers and callees, or from
their behaviour against the source, working outward from the anchored ones.

The released source is for a later version (1.10, for Linux), so the 1.666 DOS
build differs in places, and every name is an identification, not a label from
id Software. Most are firm because a string or the call structure pins them
down. A few are looser: the timer tick routine is left unnamed, and two call
sites are marked as inlined code.

The patch author had none of this in 1997. They found the same functions from
the strings and the call structure alone, and they needed only the addresses,
not the names (see [Made without Doom's source code](#made-without-dooms-source-code)).

The Doom names used by the patch:

| Doom function | `C:` | Doom variable | `D:` |
|---------------|------|---------------|------|
| `I_FinishUpdate` | `16510` | `ticcount` | `28DB4` |
| `D_ProcessEvents` | `19600` | `players[]` | `2AAE0` |
| `D_Display` | `196C0` | `demobuffer`, `demo_p` | `2AFDC`, `2AFE0` |
| `G_BuildTiccmd` | `1BFA0` | `mousex`, `mousey` | `2AFA0`, `2AFA4` |
| `G_DoLoadLevel` | `1C4B0` | `gametic` | `2B024` |
| `G_InitNew` | `1DA20` | `displayplayer`, `consoleplayer` | `2B03C`, `2B040` |
| `G_DoPlayDemo` | `1DF20` | `demorecording` | `2B054` |
| `M_Responder` | `1F420` | `gamestate` | `2B058` |
| `M_Drawer` | `20110` | `deathmatch` | `2B060` |
| `P_Random` | `20570` | `deathmatch_p`, `deathmatchstarts[]` | `2BDB8`, `2BDBC` |
| `M_WriteFile` | `20620` | `rndtable[]`, `prndindex` | `125AC`, `126B0` |
| `P_CheckSight` | `2B160` | `viewwindowx`, `viewwindowy`, `viewheight` | `31F74`, `31F78`, `31F7C` |
| `P_SpawnMobj`, `P_RemoveMobj` | `2D940`, `2DA60` | `viewangletox[]`, `xtoviewangle[]` | `34C44`, `38C80` |
| `R_PointToAngle2` | `31B40` | `setblocks`, `setdetail`, `setsizeneeded` | `38C48`, `38C4C`, `38C50` |
| `R_SetViewSize`, `R_ExecuteSetViewSize` | `31E50`, `31E70` | `tallnum[]`, `shortnum[]` | `74F58`, `74F30` |
| `R_RenderPlayerView` | `323B0` | chat input text | `75388` |
| `W_CacheLumpName`, `V_DrawPatchDirect` | `350F0`, `356A0` | `lastpress` (last scancode) | `28D6C` |
| `Z_Init`, `Z_Free`, `Z_Malloc` | `359B0`, `35A00`, `35A90` | `demoname` | `2A9F8` |
| `S_StartSound` | `3B630` | | |

### Hooks into Doom

All 22 redirected calls and jumps and the 11 in-place edits, by Doom function:

| Doom function | `C:` | Change |
|---------------|------|--------|
| timer tick | `16917` | `ticcount++` replaced: freeze, slow motion and fast-forward work by holding back or adding tics |
| `I_Quit` | `170C4` | Before `D_QuitNetGame`: a demo still being recorded is written to disk, so quitting does not lose it |
| `D_ProcessEvents` | `19624` | Before `M_Responder`: the demo keys get the event first |
| `D_Display` | `196C0`, `196CD` | At entry: the hook can skip drawing the whole frame (fast-forward), signalled back through the carry flag; `jne` becomes `jb` to read it |
| `D_Display` | `19774`, `197A9`, `197C0` | `viewheight == 200` tests changed so the shorter 187-line view during demos still counts as full screen |
| `D_Display` | `19978` | Before `M_Drawer`: demo bar and time, two-player overlay, frags, direction marker, crosshair |
| `D_Display` | `19986` | Before `I_FinishUpdate`: the opponent window |
| `D_DoomMain` | `1A93C` | After `Z_Init`: read `doomkit.cfg` |
| `D_DoomMain` | `1AA53` | A call NOPed out, and in data at `D:216B4` the first `=` of the "This version of DOOM has been modified" banner is set to 0, so the banner and its key wait are gone |
| `G_BuildTiccmd` | `1C3F5` | "FLICER" quick turn (key `K`) |
| `G_BuildTiccmd` | `1C4A0` | At the end: run-up macro, BFG muffler, sight check between the two players |
| `G_DoLoadLevel` | `1C5BD` | At the end: rebuild the cache of deathmatch starts used for the respawn view |
| `G_Ticker` | `1C995` | Before `G_InitNew`: reset the patch's state |
| `G_Ticker` | `1CA7B` | When copying a player's ticcmd: if the player is dead, set button bit `0x40` |
| `G_Ticker` | `1CAC4` | Demo reading: the 16-bit `angleturn` of version 110 demos |
| `G_DoNewGame` | `1DA0A` | Before `G_InitNew`: reset the patch's state |
| `G_WriteDemoTiccmd` | `1DD4E`, `1DD66`, `1DDA5` | Write the full 16-bit `angleturn`: 5 bytes per tic instead of 4 |
| `G_BeginRecording` | `1DE89` | Demo version byte 106 → 110 |
| `G_DoPlayDemo` | `1DF53` | Accept versions 106 and 110 |
| `G_DoPlayDemo` | `1DFFA` | Measure the demo's length for the progress bar and start the demo tools |
| `G_CheckDemoStatus` | `1E14D` | Before `D_AdvanceDemo`: reset the patch's state |
| `M_Responder` | `1F8A0` | Dispatch the 12 hotkeys (ignored while chat is typed) |
| `P_SpawnMobj` | `2D9B5` | `P_Random` returns 0 while the patch spawns its temporary objects for the respawn view, so the random sequence, and with it demo sync, is not disturbed |
| `R_SetViewSize` | `31E50` | Remember the size the player asked for |
| `R_ExecuteSetViewSize` | `31E91` | Full-screen view height 200 → 187 during demo playback, leaving room for the progress bar |
| `R_ExecuteSetViewSize` | `31FBD` | Instead of `R_InitTextureMapping`: copy the cached angle tables |
| `V_DrawPatchDirect` | `3578F` | Column loop: colour shift when the `lchc` marker is on the stack (red frame, coloured numbers) |

The bit `0x40` set for dead players and the exact sequence of the temporary
spawns were read from the code and not traced further in the game.

### Method

- Strings and headers read directly from the files.
- The LE header, object table, page map and fixup records of DOOM2.EXE parsed
  to locate the code blocks and the borrowed pointer.
- The injected code disassembled with Capstone as 32-bit x86, and Doom's own
  code around every call and variable it uses disassembled to name them (see
  [Disassembly](#disassembly)).
- Every patch site compared against the original DOOM2.EXE (pirated 1.666) to
  confirm the bytes being replaced are sensible instructions and that the hooks
  return to the original targets.
- The patched executable run in DOSBox Staging 0.83.1, where the opponent window
  was seen on screen.

## License

`patch.py` and this README are released under the [MIT License](LICENSE). The
MIT License does not cover the files in `vendor/` (see [Contents](#contents)).
Doom II is © id Software.
