// Run the same solver and button handlers as the offline browser lab.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '..', 'pulse-order.html'), 'utf8');
const code = html.split('<script>')[1].split('</script>')[0];
const stub = () => ({setAttribute() {}, dataset: {}, clientWidth: 319});
const elements = Object.fromEntries(Array.from(html.matchAll(/id="([^"]+)"/g), m => [m[1], stub()]));
elements.load.value = html.match(/id="load" value="(\d+)"/)[1];
elements.timing.value = html.match(/option value="([^"]+)"/)[1];
const controls = {};
for (const key of ['b', 'mode']) {
    const pattern = new RegExp('data-' + key + '="([0-9]+)"', 'g');
    controls['[data-' + key + ']'] = Array.from(html.matchAll(pattern), m =>
        ({dataset: {[key]: m[1]}, setAttribute() {}}));
}
const context = vm.createContext({
    document: {
        getElementById: id => elements[id],
        querySelectorAll: selector => controls[selector],
    },
    window: {addEventListener() {}},
});
vm.runInContext(code, context);
const lag = () => Array.from(vm.runInContext('[latest.a.round, latest.b.round]', context), value => value === 0 ? 0 : value);
const click = (key, value) => controls['[data-' + key + ']'].find(el => +el.dataset[key] === value).onclick();

assert.deepEqual(lag(), [19, 18]);
for (const [setting, common] of [[700, 0], [1400, 7], [2800, 24], [1750, 19]]) {
    click('b', setting);
    assert.deepEqual(lag(), [common, common]);
}
click('b', 1700);
for (const mode of [0, 1, 2]) {
    click('mode', mode);
    assert.deepEqual(lag(), [19, 18]);
    assert.match(elements.peak.textContent, mode === 2 ? /^2\.6163/ : /^< 0\.000001/);
}
for (const [, gaps] of html.matchAll(/option value="([^"]+)"/g)) {
    elements.timing.value = gaps;
    elements.timing.onchange();
    assert(!elements.curve.innerHTML.includes('NaN'));
    if (gaps === '380,380,380') assert.equal(lag()[0], lag()[1]);
    if (gaps === '780,380,210') assert.deepEqual(lag(), [18, 19]);
}
console.log('OK: pulse order, failure presets, reversed intervals and both probe controls.');
