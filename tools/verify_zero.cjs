// Exercise the actual offline script against each row of the recorded scan.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const read = name => fs.readFileSync(path.join(__dirname, '..', name), 'utf8');
const html = read('through-zero.html');
const el = () => ({style: {setProperty() {}}, classList: {toggle() {}}, appendChild() {},
    setAttribute(k, v) {this[k] = v;}});
const ids = Object.fromEntries(Array.from(html.matchAll(/id="([^"]+)"/g), m => [m[1], el()]));
const buttons = Array.from(html.matchAll(/data-ms="(\d+)"/g), m => ({...el(), dataset: {ms: m[1]}}));
assert.equal(buttons.length, 4);
ids.delay.value = html.match(/id="delay"[^>]+value="(\d+)"/)[1];
ids.interval.value = html.match(/option selected value="(\d+)"/)[1];
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0], {
    document: {getElementById: id => ids[id], createElement: el, querySelectorAll: () => buttons}
});
function rows(name) {
    const [header,...lines] = read('experiments/through-zero/results/'+name+'.csv').trim().split(/\r?\n/);
    const keys = header.split(',');
    return lines.map(s => Object.fromEntries(s.split(',').map((v,i) => [keys[i],v])));
}
function check(row) {
    for(const [i,key] of ['a','b'].entries()){
        const actual = [0,1,2,3].map(j => ids[key+j].textContent).join('');
        assert.equal(actual, String(2+i)+'0'+row.mid[i]+row.last[i]);
    }
}
assert.equal(ids.outcome.textContent, 'Keep');
const scan = rows('bands');
assert.equal(scan.length,451);
for (const r of scan) {
    ids.delay.value = r.ms;
    ids.delay.oninput();
    check(r);
    assert.equal(ids.interval.disabled,!buttons.some(b=>b.dataset.ms===r.ms));
    assert.equal(ids.notice.textContent.includes('finer'), r.ms==='2090');
}
const variants=rows('stress').filter(r=>r.block==='2' && r.j1==='0' && r.j3==='0');
assert.equal(variants.length,12);
for (const r of variants) {
    buttons.find(b=>b.dataset.ms===r.delay).onclick();
    assert.equal(ids.interval.value,'380');
    ids.interval.value = String(380+Number(r.j2));
    ids.interval.onchange();
    check(r);
}
console.log('OK: 451 sampled pauses and 12 preset timing cases.');
