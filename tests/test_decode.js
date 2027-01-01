const assert = require("assert");
const T = require("../docs/decode.js");
const run = (h) => T.decode(T.parseInput(h));
assert.deepStrictEqual(run("2e01e803000000000000"), { instruction: "PermissionedBurn.Burn", args: { amount: 1000 } });
assert.deepStrictEqual(run("2e02e80300000000000006").args, { amount: 1000, decimals: 6 });
assert.strictEqual(run("2c01").instruction, "Pausable.Pause");
assert.strictEqual(run("2e00" + "00".repeat(32)).args.authority, "1".repeat(32));
assert.strictEqual(run("0c0900000000000000" + "06").instruction, "TransferChecked");
assert.deepStrictEqual(run("1a010065cd1d0000000005103bcd0000000000"), {
  instruction: "TransferFee.TransferCheckedWithFee",
  args: { amount: 500000000, decimals: 5, fee: 13450000 },
});
assert.deepStrictEqual(run("1a05e80300e1f50500000000"), {
  instruction: "TransferFee.SetTransferFee",
  args: { basis_points: 1000, maximum_fee: 100000000 },
});
assert.throws(() => run("1a01" + "00".repeat(16)), /expected 19 bytes/);
assert.throws(() => run("1a05" + "00".repeat(9)), /expected 12 bytes/);
assert.throws(() => run("2e0101"), /expected 10 bytes/);
assert.throws(() => run("zz"), /neither hex nor base64/);
console.log("js ok");
