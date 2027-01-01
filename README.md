# token2022-decode

Paste Solana Token-2022 instruction data, get the instruction name and its arguments back.

**Live page: https://gerardrecinto.github.io/token2022-decode/** (runs in your browser, nothing is uploaded)

```
$ python3 -m token2022_decode 2e02e80300000000000006
{
  "instruction": "PermissionedBurn.BurnChecked",
  "args": {
    "amount": 1000,
    "decimals": 6
  }
}
```

No install and no dependencies. Python 3.8 or newer. Input is hex (with or without `0x`) or base64, as an argument or on stdin.

## What it decodes

- Core token instructions: Transfer, Approve, MintTo, Burn, TransferChecked, MintToChecked, BurnChecked (amount and decimals).
- Extension instructions by name: TransferFee, DefaultAccountState, MemoTransfer, InterestBearingMint, CpiGuard, TransferHook, MetadataPointer, GroupPointer, GroupMemberPointer, ScaledUiAmount, Pausable, PermissionedBurn.
- Arguments for PermissionedBurn (Initialize, Burn, BurnChecked), Pausable (Initialize, Pause, Resume) and TransferFee (TransferCheckedWithFee, SetTransferFee).

Other extension instructions are named but their arguments are not decoded. Data with the wrong length for its instruction is rejected with a message, not guessed at.

## Where the layouts come from

Instruction tags and byte layouts are taken from the [`pinocchio-token-2022`](https://crates.io/crates/pinocchio-token-2022) 0.3.1 source. `PermissionedBurn` is tag 46, followed by a one byte instruction tag (0 initialize, 1 burn, 2 burn checked) and the arguments. This is the same encoding used by my Anchor change that adds the CPI helpers: [solana-foundation/anchor#5388](https://github.com/solana-foundation/anchor/pull/5388).

The decoder has not been checked against live mainnet transactions.

## Tests

```
python3 -m unittest discover -s tests -t .
node tests/test_decode.js
```

The Python CLI and the page share the same tables and are tested separately.

## License

MIT
