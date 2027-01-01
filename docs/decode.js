(function (root) {
  const B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz";
  const CORE = {3:["Transfer",0],4:["Approve",0],7:["MintTo",0],8:["Burn",0],12:["TransferChecked",1],14:["MintToChecked",1],15:["BurnChecked",1]};
  const EXT = {
    25:["MintCloseAuthority",{}],
    26:["TransferFee",{0:"InitializeTransferFeeConfig",1:"TransferCheckedWithFee",2:"WithdrawWithheldTokensFromMint",3:"WithdrawWithheldTokensFromAccounts",4:"HarvestWithheldTokensToMint",5:"SetTransferFee"}],
    28:["DefaultAccountState",{0:"Initialize",1:"Update"}],
    30:["MemoTransfer",{0:"Enable",1:"Disable"}],
    33:["InterestBearingMint",{0:"Initialize",1:"UpdateRate"}],
    34:["CpiGuard",{0:"Enable",1:"Disable"}],
    35:["PermanentDelegate",{}],
    36:["TransferHook",{0:"Initialize",1:"Update"}],
    39:["MetadataPointer",{0:"Initialize",1:"Update"}],
    40:["GroupPointer",{0:"Initialize",1:"Update"}],
    41:["GroupMemberPointer",{0:"Initialize",1:"Update"}],
    43:["ScaledUiAmount",{0:"Initialize",1:"UpdateMultiplier"}],
    44:["Pausable",{0:"Initialize",1:"Pause",2:"Resume"}],
    46:["PermissionedBurn",{0:"Initialize",1:"Burn",2:"BurnChecked"}],
  };
  function b58encode(b) {
    let n = 0n; for (const x of b) n = (n << 8n) | BigInt(x);
    let s = ""; while (n > 0n) { s = B58[Number(n % 58n)] + s; n /= 58n; }
    let z = 0; while (z < b.length && b[z] === 0) z++;
    return "1".repeat(z) + s;
  }
  function parseInput(t) {
    let s = t.replace(/\s+/g, ""); if (/^0x/i.test(s)) s = s.slice(2);
    if (/^([0-9a-f]{2})*$/i.test(s)) return Uint8Array.from(s.match(/../g) || [], h => parseInt(h, 16));
    if (/^[A-Za-z0-9+/]*={0,2}$/.test(s) && s.length % 4 === 0) return Uint8Array.from(atob(s), c => c.charCodeAt(0));
    throw new Error("input is neither hex nor base64");
  }
  function u64(d, off) {
    const n = new DataView(d.buffer, d.byteOffset).getBigUint64(off, true);
    return n <= BigInt(Number.MAX_SAFE_INTEGER) ? Number(n) : n.toString();
  }
  function amount(d, off, dec) {
    const size = off + 8 + (dec ? 1 : 0);
    if (d.length !== size) throw new Error(`expected ${size} bytes of data, got ${d.length}`);
    const a = new DataView(d.buffer, d.byteOffset).getBigUint64(off, true);
    const out = { amount: a <= BigInt(Number.MAX_SAFE_INTEGER) ? Number(a) : a.toString() };
    if (dec) out.decimals = d[d.length - 1];
    return out;
  }
  function decode(d) {
    if (!d.length) throw new Error("empty instruction data");
    const tag = d[0];
    if (CORE[tag]) return { instruction: CORE[tag][0], args: amount(d, 1, CORE[tag][1]) };
    if (EXT[tag]) {
      const [ext, subs] = EXT[tag];
      if (d.length < 2 || !(d[1] in subs)) throw new Error(`unknown ${ext} instruction`);
      const sub = subs[d[1]]; let args = {};
      if (ext === "PermissionedBurn" || ext === "Pausable") {
        if (sub === "Initialize") {
          if (d.length !== 34) throw new Error(`expected 34 bytes of data, got ${d.length}`);
          args.authority = b58encode(d.slice(2, 34));
        } else if (ext === "PermissionedBurn") args = amount(d, 2, sub === "BurnChecked");
        else if (d.length !== 2) throw new Error(`expected 2 bytes of data, got ${d.length}`);
      } else if (ext === "TransferFee") {
        if (sub === "TransferCheckedWithFee") {
          if (d.length !== 19) throw new Error(`expected 19 bytes of data, got ${d.length}`);
          args = { amount: u64(d, 2), decimals: d[10], fee: u64(d, 11) };
        } else if (sub === "SetTransferFee") {
          if (d.length !== 12) throw new Error(`expected 12 bytes of data, got ${d.length}`);
          args = { basis_points: new DataView(d.buffer, d.byteOffset).getUint16(2, true), maximum_fee: u64(d, 4) };
        }
      }
      return { instruction: `${ext}.${sub}`, args };
    }
    throw new Error(`unsupported instruction tag ${tag}`);
  }
  root.Token2022Decode = { decode, parseInput, b58encode };
  if (typeof module !== "undefined") module.exports = root.Token2022Decode;
})(typeof window !== "undefined" ? window : globalThis);
