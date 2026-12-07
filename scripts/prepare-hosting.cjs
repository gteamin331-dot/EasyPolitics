const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'hosting-dist');
for (const name of ['index.html', 'assets']) {
  if (!fs.existsSync(path.join(root, name))) throw new Error('Missing site file: ' + name);
}
fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(out, { recursive: true });
fs.copyFileSync(path.join(root, 'index.html'), path.join(out, 'index.html'));
fs.cpSync(path.join(root, 'assets'), path.join(out, 'assets'), { recursive: true });
console.log('EasyPolitics Hosting files prepared.');
