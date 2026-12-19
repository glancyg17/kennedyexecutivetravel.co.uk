// Bundles main.js (three.js r181) into /assets/js/home3d.js.
// One-off setup in a scratch folder:  npm i three@0.181.2 esbuild
// Then:  NODE_PATH=/that/folder/node_modules node --preserve-symlinks tools/site/home3d/build.mjs
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const nm = process.env.NODE_PATH;
const { build } = createRequire(nm + '/')('esbuild');
const here = path.dirname(fileURLToPath(import.meta.url));
await build({ entryPoints: [here + '/main.js'], bundle: true, minify: true, format: 'iife', target: 'es2020', nodePaths: [nm],
  outfile: path.resolve(here, '../../../assets/js/home3d.js'), legalComments: 'none' });
console.log('built assets/js/home3d.js');
