// Called by CI with an independently downloaded official BEam validator.
const fs = require('node:fs');
const path = require('node:path');
const [validator, archive] = process.argv.slice(2);
if (!validator || !archive) throw Error('usage: node scripts/check_upstream.cjs validator.js theme.zip');
const beam = require(path.resolve(validator));
(async () => {
  const entries = await beam.unzip(fs.readFileSync(archive));
  const theme = await beam.validate(entries);
  if (theme.manifest.name !== 'Lunar Odyssey' || !theme.hasFace || !theme.hasMenu || theme.icons.length !== 24 || theme.animationAssets.length !== 6) throw Error('unexpected upstream validation result');
  console.log(`PASS: upstream BEam parser, ${theme.icons.length} icons, ${theme.animationAssets.length} animation assets.`);
})().catch(error => { console.error(error); process.exitCode = 1; });
