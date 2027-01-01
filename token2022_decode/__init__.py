"""Decode Solana Token-2022 instruction data. Standard library only."""

import base64
import struct

__all__ = ["decode", "parse_input"]

B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"

# Core token instructions: tag -> (name, argument layout)
CORE = {
    3: ("Transfer", "amount"),
    4: ("Approve", "amount"),
    7: ("MintTo", "amount"),
    8: ("Burn", "amount"),
    12: ("TransferChecked", "amount_decimals"),
    14: ("MintToChecked", "amount_decimals"),
    15: ("BurnChecked", "amount_decimals"),
}

# Extension instruction tag 'Extension' -> (name, {sub tag: (name, layout)})
EXT = {
    25: ("MintCloseAuthority", {}),
    26: ("TransferFee", {0: "InitializeTransferFeeConfig", 1: "TransferCheckedWithFee",
                         2: "WithdrawWithheldTokensFromMint", 3: "WithdrawWithheldTokensFromAccounts",
                         4: "HarvestWithheldTokensToMint", 5: "SetTransferFee"}),
    28: ("DefaultAccountState", {0: "Initialize", 1: "Update"}),
    30: ("MemoTransfer", {0: "Enable", 1: "Disable"}),
    33: ("InterestBearingMint", {0: "Initialize", 1: "UpdateRate"}),
    34: ("CpiGuard", {0: "Enable", 1: "Disable"}),
    35: ("PermanentDelegate", {}),
    36: ("TransferHook", {0: "Initialize", 1: "Update"}),
    39: ("MetadataPointer", {0: "Initialize", 1: "Update"}),
    40: ("GroupPointer", {0: "Initialize", 1: "Update"}),
    41: ("GroupMemberPointer", {0: "Initialize", 1: "Update"}),
    43: ("ScaledUiAmount", {0: "Initialize", 1: "UpdateMultiplier"}),
    44: ("Pausable", {0: "Initialize", 1: "Pause", 2: "Resume"}),
    46: ("PermissionedBurn", {0: "Initialize", 1: "Burn", 2: "BurnChecked"}),
}


def b58encode(raw: bytes) -> str:
    n = int.from_bytes(raw, "big")
    out = ""
    while n:
        n, r = divmod(n, 58)
        out = B58[r] + out
    return "1" * (len(raw) - len(raw.lstrip(b"\0"))) + out


def parse_input(text: str) -> bytes:
    """Accept hex (with or without 0x) or base64."""
    s = "".join(text.split())
    if s.lower().startswith("0x"):
        s = s[2:]
    try:
        return bytes.fromhex(s)
    except ValueError:
        pass
    try:
        return base64.b64decode(s, validate=True)
    except ValueError:
        raise ValueError("input is neither hex nor base64") from None


def _amount(data: bytes, offset: int, with_decimals: bool):
    size = offset + 8 + (1 if with_decimals else 0)
    if len(data) != size:
        raise ValueError(f"expected {size} bytes of data, got {len(data)}")
    out = {"amount": struct.unpack_from("<Q", data, offset)[0]}
    if with_decimals:
        out["decimals"] = data[-1]
    return out


def decode(data: bytes) -> dict:
    """Return {'instruction': name, 'args': {...}} or raise ValueError."""
    if not data:
        raise ValueError("empty instruction data")
    tag = data[0]
    if tag in CORE:
        name, layout = CORE[tag]
        return {"instruction": name, "args": _amount(data, 1, layout == "amount_decimals")}
    if tag in EXT:
        ext, subs = EXT[tag]
        if len(data) < 2 or data[1] not in subs:
            raise ValueError(f"unknown {ext} instruction")
        sub = subs[data[1]]
        args = {}
        if ext == "PermissionedBurn":
            if sub == "Initialize":
                if len(data) != 34:
                    raise ValueError("expected 34 bytes of data, got %d" % len(data))
                args["authority"] = b58encode(data[2:34])
            elif sub == "Burn":
                args = _amount(data, 2, False)
            else:
                args = _amount(data, 2, True)
        elif ext == "Pausable":
            if sub == "Initialize":
                if len(data) != 34:
                    raise ValueError("expected 34 bytes of data, got %d" % len(data))
                args["authority"] = b58encode(data[2:34])
            elif len(data) != 2:
                raise ValueError("expected 2 bytes of data, got %d" % len(data))
        elif ext == "TransferFee":
            if sub == "TransferCheckedWithFee":
                if len(data) != 19:
                    raise ValueError("expected 19 bytes of data, got %d" % len(data))
                args["amount"] = struct.unpack_from("<Q", data, 2)[0]
                args["decimals"] = data[10]
                args["fee"] = struct.unpack_from("<Q", data, 11)[0]
            elif sub == "SetTransferFee":
                if len(data) != 12:
                    raise ValueError("expected 12 bytes of data, got %d" % len(data))
                args["basis_points"] = struct.unpack_from("<H", data, 2)[0]
                args["maximum_fee"] = struct.unpack_from("<Q", data, 4)[0]
        return {"instruction": f"{ext}.{sub}", "args": args}
    raise ValueError(f"unsupported instruction tag {tag}")
