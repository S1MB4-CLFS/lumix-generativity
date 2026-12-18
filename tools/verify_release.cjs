// Exercise the exact in-page solver, without DOM or network dependencies.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const read = file => fs.readFileSync(path.join(__dirname, '..', file), 'utf8');
const html = read('let-go.html');
const body = html.split('<script>')[1].split('// End of numerical model')[0];
const {prepare, solver, lag, command, follow, observe, sample, compare, WAIT, WINDOW} =
    new Function(body + '\nreturn {prepare,solver,lag,command,follow,observe,sample,compare,WAIT,WINDOW}')();

function records(name) {
    const [header, ...lines] = read('experiments/through-zero/results/'+name+'.csv').trim().split(/\r?\n/);
    const keys = header.split(',');
    return lines.map(s => Object.fromEntries(s.split(',').map((v,i) => [keys[i],v])));
}
const published = [...records('detail'), ...records('window')];
const speedSum = s => s.slice(24).reduce((x,y) => x+y,0);
const full = process.argv.includes('--full');
const cases = [
    // Nominal 380 ms. Digits run A-forward, B-forward, A-reverse, B-reverse.
    // Each row specifies independent and temporarily connected results.
    [1.432, '2233', '1230'],
    [1.528, '2001', '3030'],
    [1.52925, '2000', '3000'],
    [1.530, '3000', '3000'],
    [1.535, '3000', '3001'],
    [1.580, '0030', '0123'],
    [1.700, '1201', '1201']
];
for(const [,strength] of html.matchAll(/data-b="([^"]+)"/g)){
    assert(cases.some(c => c[0] === +strength), 'untested preset');
}

const track = new Float64Array(WAIT+1).fill(10.02);
assert(!observe(track,WINDOW-1).held);
assert(observe(track,WINDOW).held);
track[0]=6; // Same phase, a full turn away.
assert(!observe(track,WINDOW).held);
assert(observe(track,WINDOW+1).held);

let n=0, matched=0;
const reference=new Map();
for(const steps of (full ? [1,2,4] : [1])){
    const pair=prepare(steps);
    assert.deepEqual(pair.map(s=>Math.round(lag(s))),[94,95]);
    const twin = command([pair[0],pair[0]],'F',1.528,380,.5,steps);
    const solo = command(pair,'F',1.528,380,0,steps);
    assert.deepEqual(twin[0],twin[1]);
    assert.deepEqual(twin[0],solo[0], 'relaxed bridge disturbed identical trajectories');
    const released=solo[0].slice(), sum=speedSum(released);
    solver(released,steps)(WAIT,0,0);
    assert(Math.abs(sum-speedSum(released))<1e-8,'unpowered angular momentum changed');

    for(const [b,separate,joined] of cases)for(const middle of (full?[379,380,381]:[380])){
        const trials = (link,motor) => ['F','R'].flatMap(order =>
            command(pair,order,b,middle,link,steps).map(s=>follow(s,steps,motor)));
        const active=trials(0,40), free=trials(0,0), contact=trials(.5,0);
        const all=[active,free,contact].map(t=>sample(t,WAIT));
        assert(all.every(s=>s.all), 'unresolved route at '+[steps,b,middle]);
        const codes=all.map(s=>s.rows.map(r=>r.phase).join(''));
        if(middle===380)assert.deepEqual(codes,[separate,separate,joined]);
        const key=b+'-'+middle;
        if(steps===1)reference.set(key,codes);
        else assert.deepEqual(codes,reference.get(key),'step sensitivity at '+key);
        for(let i=0;i<4;i++){
            for(const metric of ['data','rpm'])assert.equal(active[i][metric][0],free[i][metric][0]);
            assert(Math.abs(active[i].rpm[WAIT]-443)<.001);
            assert(Math.abs(active[i].rpm[WAIT]-free[i].rpm[WAIT])>1);
            const rec = published.filter(r=>+r.nh===steps && +r.strength===b &&
                +r.j1===0 && +r.j2===middle-380 && +r.j3===0 &&
                +r.initial===2+i%2 && r.command===(i<2?'F':'R'));
            for(const r of rec){
                assert.equal(all[0].rows[i].phase,+r.phase);
                if(r.lag)assert(Math.abs(all[0].rows[i].q-Number(r.lag))<1e-6);
                matched++;
            }
        }
        const delta=compare(all[1],all[2]);
        if(b===1.535){
            assert.deepEqual(delta[0].before,delta[0].after);
            assert.deepEqual(delta[1],{before:[0],after:[0,1],added:[1],lost:[]});
        }
        if(middle===380 && b===1.528){
            assert.deepEqual(delta[2].added,[3]);
            assert.deepEqual(delta[2].lost,[1,2]);
        }
        if(middle===380 && b===1.580){
            assert.deepEqual(delta[2].added,[1,2]);
            assert.deepEqual(delta[2].lost,[]);
            assert.deepEqual(delta.slice(0,2).map(d=>d.lost),[[3],[0]]);
        }
        if(b===1.700)assert.deepEqual(all[1].sets,all[2].sets);
        if(b===1.528 && middle===380){
            const repeat=trials(0,0);
            assert.deepEqual(repeat,free);
        }
        n++;
    }
}
assert(matched>=12);
console.log('OK: '+n+' settings, '+n*12+' release traces and '+matched+' checks against archived records.');
