#!/usr/bin/env python3
"""Annotated disassembly of the code ANGEL.EXE injects into DOOM2.EXE.

Usage: python3 tools/disasm.py vendor/ANGEL.EXE > disasm/angel.lst
Needs Capstone: pip install capstone

Only ANGEL.EXE is read. The Doom names below were identified by reading the
pirated 1.666 DOOM2.EXE (strings, call structure, and Doom's later-released
source as a guide); the executable has no symbols, so every name is a match,
not a label from id Software.

Address spaces used in the listing
  C:xxxxx  offset in DOOM2.EXE's 32-bit code object (LE object 1).
           DOOM2.EXE file offset = C + 0x3FA14.
  D:xxxxx  offset in Doom's data object (LE object 3), which is what
           Doom's own absolute operands hold and what [esi+X] reaches.
           DOOM2.EXE file offset = D + 0x82A14 (for initialised data).
  Code1 runs at C:41050 (file 0x80A64). Code2 is assumed by the patch to run
  at C:43020 (file 0x81A34 is in object 2, which DOS/4GW loads one page after
  object 1). In the injected code, esi = base of Doom's data object and
  edi = base of Code2, which starts with the patch's own data block.
"""

import struct
import sys

from capstone import CS_ARCH_X86, CS_MODE_32, Cs
from capstone.x86 import X86_OP_IMM, X86_OP_MEM, X86_REG_EDI, X86_REG_ESI

CODE1 = (0x200, 0xCD8, 0x41050)  # (offset in ANGEL.EXE, length, C: address)
CODE2 = (0xEE0, 0x861, 0x43020)
TABLE = (0x1A07, 0x1B73)
FILE_TO_C = 0x3FA14

# Data inside Code2 (edi-relative ranges that are not code).
CODE2_DATA = [(0x000, 0x185), (0x337, 0x373)]

DOOM_FUNCS = {
    0x16510: "I_FinishUpdate",
    0x16917: "I_TimerISR+? (ticcount++)",
    0x19600: "D_ProcessEvents",
    0x196C0: "D_Display",
    0x196CC: "D_Display+0xC (after the relocated prologue)",
    0x19B40: "D_AdvanceDemo",
    0x1B600: "NetUpdate",
    0x1BBF0: "D_QuitNetGame",
    0x1C4B0: "G_DoLoadLevel",
    0x1C5C2: "G_DoLoadLevel epilogue",
    0x1C5E0: "G_Responder",
    0x1DA20: "G_InitNew",
    0x1DF20: "G_DoPlayDemo",
    0x1DF58: "G_DoPlayDemo: 'Demo is from a different game version!'",
    0x1DF65: "G_DoPlayDemo: version accepted",
    0x1F420: "M_Responder",
    0x20110: "M_Drawer",
    0x20570: "P_Random",
    0x20620: "M_WriteFile",
    0x2B160: "P_CheckSight",
    0x2D940: "P_SpawnMobj",
    0x2DA60: "P_RemoveMobj",
    0x31B40: "R_PointToAngle2",
    0x31C70: "R_InitTextureMapping",
    0x31E50: "R_SetViewSize",
    0x31E70: "R_ExecuteSetViewSize",
    0x323B0: "R_RenderPlayerView",
    0x350F0: "W_CacheLumpName",
    0x356A0: "V_DrawPatchDirect",
    0x359B0: "Z_Init",
    0x35A00: "Z_Free",
    0x35A90: "Z_Malloc",
    0x3B630: "S_StartSound",
}

DOOM_VARS = {
    0x01958: "scantokey[]",
    0x125AC: "rndtable[]",
    0x126B0: "prndindex",
    0x28D6C: "lastpress (last keyboard scancode)",
    0x28DB4: "ticcount",
    0x2A9F8: "demoname",
    0x2AAE0: "players[] (player_t is 0x118 bytes)",
    0x2AB58: "players[0].weaponowned[wp_fist] (used as 'in game')",
    0x2AFDC: "demobuffer",
    0x2AFE0: "demo_p",
    0x2B014: "nodrawers",
    0x2B024: "gametic",
    0x2AFA0: "mousex",
    0x2AFA1: "mousex, bits 8-15",
    0x2AFA4: "mousey",
    0x2B03C: "displayplayer",
    0x2B040: "consoleplayer",
    0x2B054: "demorecording",
    0x2B058: "gamestate",
    0x2B060: "deathmatch",
    0x2B06C: "gameaction",
    0x2BDB8: "deathmatch_p",
    0x2BDBC: "deathmatchstarts[]",
    0x31F74: "viewwindowx",
    0x31F78: "viewwindowy",
    0x31F7C: "viewheight",
    0x34C44: "viewangletox[]",
    0x38C48: "setblocks",
    0x38C4C: "setdetail",
    0x38C50: "setsizeneeded",
    0x38C80: "xtoviewangle[]",
    0x74F30: "shortnum[] (small digits)",
    0x75388: "w_chat text (chat input line)",
    0x74F58: "tallnum[] (big red digits)",
}

PLAYER_FIELDS = {
    0x00: "mo", 0x20: "health", 0x24: "armorpoints", 0x60: "frags[]",
    0x70: "readyweapon", 0x78: "weaponowned[]", 0x9C: "ammo[]",
}

PATCH_VARS = {
    0x000: "options (word)",
    0x002: "hotkeys[12]",
    0x00E: "key_slowmo '.'",
    0x00F: "key_fastforward ','",
    0x010: "key_freeze '/'",
    0x011: "window_linger (frames after respawn)",
    0x012: "viewtables_state",
    0x013: "spawning_cache_mobjs",
    0x014: "rebuild_dmstart_cache",
    0x017: "macro_forward_tics",
    0x018: "macro_back_tics",
    0x019: "numplayers",
    0x01A: "demo_is_v110",
    0x01B: "chat_active",
    0x01C: "fullscreen (setblocks - 10)",
    0x01D: "sight_alert_cooldown",
    0x021: "demo_playing",
    0x022: "normal_speed (0 = fast-forward)",
    0x024: "slowmo",
    0x025: "slowmo_phase",
    0x026: "frozen",
    0x02B: "window_yoffset",
    0x02C: "bfg_counter",
    0x02D: "opponent_in_sight",
    0x02E: "pending_setblocks",
    0x02F: "pending_setdetail",
    0x030: "freeze_latch",
    0x031: "flicer_latch",
    0x0F0: "num_dmstarts",
    0x0F4: "dmstart_mobjs",
    0x0F8: "demo_start",
    0x0FC: "demo_length",
    0x124: "viewtables_small",
    0x128: "viewtables_full",
    0x148: "goto_seconds",
    0x337: "hotkey_table[12] (key byte, dword handler)",
}

# Hook sites in Doom: C: address -> (Doom function, what was there).
HOOKS = {
    0x16917: ("timer tick routine", "jmp: ticcount++ replaced (freeze, slow motion, fast-forward)"),
    0x170C4: ("I_Quit", "call D_QuitNetGame -> save a demo still being recorded first"),
    0x19624: ("D_ProcessEvents", "call M_Responder -> demo keys first"),
    0x196C0: ("D_Display", "jmp at entry: may skip drawing the frame (fast-forward)"),
    0x196CD: ("D_Display", "byte 0x85 -> 0x82: jne -> jb, reads the hook's carry flag"),
    0x19774: ("D_Display", "viewheight == 200 test -> viewheight >= 185 (187 with the demo bar)"),
    0x19978: ("D_Display", "call M_Drawer -> demo bar, time, overlay, crosshair first"),
    0x19986: ("D_Display", "call I_FinishUpdate -> opponent window first"),
    0x197A9: ("D_Display", "viewheight == 200 test -> >= 185"),
    0x197C0: ("D_Display", "viewheight == 200 test -> >= 185"),
    0x1A93C: ("D_DoomMain", "call Z_Init -> then read doomkit.cfg"),
    0x1AA53: ("D_DoomMain", "call removed: no key wait after the 'modified' banner"),
    0x1C3F5: ("G_BuildTiccmd", "forward += mousey: 'FLICER' flips mousex bit 12 and clears strafe = 180 degree turn"),
    0x1C4A0: ("G_BuildTiccmd", "epilogue: run-up macro, BFG muffler, sight check"),
    0x1C5BD: ("G_DoLoadLevel", "epilogue: rebuild the deathmatch-start cache"),
    0x1C995: ("G_Ticker (inlined G_DoNewGame)", "call G_InitNew -> reset patch state first"),
    0x1CA7B: ("G_Ticker", "ticcmd copy: if the player is dead, set button bit 0x40"),
    0x1CAC4: ("G_Ticker (inlined G_ReadDemoTiccmd)", "read the 16-bit angleturn of v110 demos"),
    0x1DA0A: ("G_DoNewGame", "call G_InitNew -> reset patch state first"),
    0x1DD4E: ("G_WriteDemoTiccmd", "store the full 16-bit angleturn (5-byte tics)"),
    0x1DD66: ("G_WriteDemoTiccmd", "demo_p += 4 -> 5"),
    0x1DDA5: ("G_WriteDemoTiccmd", "read-back of the written tic adjusted for 16-bit angleturn"),
    0x1DE89: ("G_BeginRecording", "demo version byte 106 -> 110"),
    0x1DF53: ("G_DoPlayDemo", "version check: accept 106 and 110"),
    0x1DFFA: ("G_DoPlayDemo", "measure demo length, start demo tools"),
    0x1E14D: ("G_CheckDemoStatus", "call D_AdvanceDemo -> reset patch state first"),
    0x1F8A0: ("M_Responder", "cmp edx,0xBF -> hotkey dispatch"),
    0x2D9B5: ("P_SpawnMobj", "call P_Random -> 0 while caching spawn spots (demo sync)"),
    0x31E50: ("R_SetViewSize", "jmp at entry: remember the requested size"),
    0x31E91: ("R_ExecuteSetViewSize", "full-screen viewheight 200 -> 187 during demo playback (room for the bar)"),
    0x31FBD: ("R_ExecuteSetViewSize", "call R_InitTextureMapping -> cached tables"),
    0x3578F: ("V_DrawPatchDirect", "column loop: colour shift for the patch's numbers"),
}


def c_name(addr):
    if addr in DOOM_FUNCS:
        return DOOM_FUNCS[addr]
    return None


def main():
    if len(sys.argv) != 2:
        print("usage: python3 tools/disasm.py vendor/ANGEL.EXE", file=sys.stderr)
        return 2
    angel = open(sys.argv[1], "rb").read()

    # Hook table: which injected address each Doom site jumps to.
    entries = {}
    hooks = []
    p = TABLE[0]
    while p < TABLE[1]:
        off, size = struct.unpack("<IH", angel[p : p + 6])
        data = angel[p + 6 : p + 6 + size]
        p += 6 + size
        site = off - FILE_TO_C
        target = None
        if data[0] in (0xE8, 0xE9) and size >= 5:
            target = site + 5 + struct.unpack("<i", data[1:5])[0]
            entries.setdefault(target, []).append(site)
        hooks.append((off, site, data, target))

    md = Cs(CS_ARCH_X86, CS_MODE_32)
    md.detail = True

    def code2_data(addr):
        rel = addr - CODE2[2]
        return any(a <= rel < b for a, b in CODE2_DATA) and 0 <= rel < CODE2[1]

    # First pass: internal call/jump targets for labels.
    blocks = []
    for src, size, base in (CODE1, CODE2):
        blob = angel[src : src + size]
        insns = []
        pos = 0
        while pos < size:
            addr = base + pos
            if base == CODE2[2] and code2_data(addr):
                rel = pos
                end = next(b for a, b in CODE2_DATA if a <= rel < b)
                insns.append(("data", addr, blob[pos:end]))
                pos = end
                continue
            i = next(md.disasm(blob[pos:], addr, count=1), None)
            if i is None:
                insns.append(("data", addr, blob[pos : pos + 1]))
                pos += 1
                continue
            insns.append(("insn", addr, i))
            pos += i.size
        blocks.append((base, size, insns))

    inside = lambda a: any(b <= a < b + s for b, s, _ in blocks)
    labels = {}
    for _, _, insns in blocks:
        for kind, addr, i in insns:
            if kind != "insn" or not i.operands:
                continue
            op = i.operands[0]
            if i.group(1) or i.group(2) or i.mnemonic.startswith("j") or i.mnemonic == "call":
                if op.type == X86_OP_IMM and inside(op.imm):
                    labels.setdefault(op.imm, "sub" if i.mnemonic == "call" else "loc")

    def patch_string(rel):
        base = CODE2[0] + rel
        if not (0 <= rel < 0x185):
            return None
        end = angel.find(b"\0", base, base + 40)
        s = angel[base:end] if end > base else b""
        if len(s) >= 2 and all(32 <= c < 127 for c in s):
            return s.decode()
        return None

    out = []
    w = out.append
    w("; Annotated disassembly of the code ANGEL.EXE injects into DOOM2.EXE 1.666 (pirated)")
    w("; Generated by tools/disasm.py from vendor/ANGEL.EXE. See the README for the method.")
    w("; C:xxxxx = Doom code object offset (file = C + 0x3FA14), D:xxxxx = Doom data object offset.")
    w("; esi = Doom data base, edi = patch data block (start of Code2). Names are identifications.")
    w("")
    w("; ---------------- Hook table (33 records written into DOOM2.EXE) ----------------")
    for off, site, data, target in hooks:
        where, what = HOOKS.get(site, ("?", ""))
        if off >= 0x82A14:
            where, what = "data", "first '=' of the 'This version of DOOM has been modified' banner -> 0 (banner removed)"
            loc = "D:%05X" % (off - 0x82A14)
        else:
            loc = "C:%05X" % site
        tgt = " -> C:%05X" % target if target is not None else ""
        w("; file %06X  %-8s  %-26s %-28s%s  ; %s" % (off, loc, data.hex(), where, tgt, what))
    w("")

    for (base, size, insns), name in zip(blocks, ("Code1", "Code2")):
        w("; ================= %s: C:%05X-C:%05X (%d bytes) =================" % (name, base, base + size, size))
        for kind, addr, i in insns:
            if addr in entries:
                w("")
                for site in entries[addr]:
                    where, what = HOOKS.get(site, ("?", ""))
                    w("; ---- entry from C:%05X in %s: %s" % (site, where, what))
            if addr in labels:
                w("%s_%05X:" % (labels[addr], addr))
            if kind == "data":
                rel = addr - CODE2[2]
                data = i
                if base == CODE2[2] and rel == 0:
                    w("; ---- patch data block (edi+0x000 .. edi+0x185)")
                    k = 0
                    while k < len(data):
                        s = patch_string(k)
                        field = PATCH_VARS.get(k)
                        if s and not field:
                            w("C:%05X  edi+%03X  db %-40s" % (addr + k, k, repr(s)))
                            k += len(s) + 1
                            continue
                        chunk = data[k : k + 16]
                        nxt = [f for f in list(PATCH_VARS) if k < f < k + 16]
                        nxt += [j for j in range(k + 1, min(k + 16, len(data))) if patch_string(j) and (j == 0 or data[j - 1] == 0)]
                        stop = min(nxt) if nxt else k + len(chunk)
                        chunk = data[k:stop]
                        note = ("  ; " + field) if field else ""
                        w("C:%05X  edi+%03X  db %s%s" % (addr + k, k, chunk.hex(" "), note))
                        k = stop
                elif base == CODE2[2] and rel == 0x337:
                    w("; ---- hotkey dispatch table (edi+0x337): key byte (filled at start-up), handler = edi + dword")
                    for k in range(0, len(data), 5):
                        key = data[k]
                        h = struct.unpack("<I", data[k + 1 : k + 5])[0]
                        w("C:%05X  edi+%03X  db %02X ; dd edi+%03X -> C:%05X" % (addr + k, rel + k, key, h, CODE2[2] + h))
                else:
                    w("C:%05X  db %s" % (addr, data.hex(" ")))
                continue
            notes = []
            for op in i.operands:
                if op.type == X86_OP_IMM:
                    t = op.imm
                    if i.mnemonic in ("call", "jmp") or i.mnemonic.startswith("j"):
                        if inside(t):
                            notes.append("%s_%05X" % (labels.get(t, "loc"), t))
                        else:
                            n = c_name(t)
                            notes.append("Doom %s" % n if n else "Doom C:%05X" % t)
                    elif t == 0x6368636C:
                        notes.append("'lchc' colour marker")
                elif op.type == X86_OP_MEM:
                    if op.mem.base == X86_REG_ESI and op.mem.index == 0 and op.mem.disp >= 0x100:
                        d = op.mem.disp
                        n = DOOM_VARS.get(d)
                        if n is None:
                            for b, nm in DOOM_VARS.items():
                                if nm.endswith("]") and b < d < b + 0x118 * 4 and b == 0x2AAE0:
                                    n = "players[%d].%s" % ((d - b) // 0x118, PLAYER_FIELDS.get((d - b) % 0x118, "+0x%X" % ((d - b) % 0x118)))
                        notes.append("D:%05X %s" % (d, n or ""))
                    elif op.mem.base == X86_REG_EDI and op.mem.index == 0:
                        d = op.mem.disp
                        n = PATCH_VARS.get(d) or (repr(patch_string(d)) if patch_string(d) else None)
                        if n:
                            notes.append(n)
            if addr == 0x41545:
                notes.append("out to unused port 0xFF (harmless, probably a leftover marker)")
            text = "%s %s" % (i.mnemonic, i.op_str)
            w("C:%05X  %-22s %-40s%s" % (addr, i.bytes.hex(), text, ("; " + "; ".join(notes)) if notes else ""))
        w("")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
