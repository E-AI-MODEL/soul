import test from 'node:test';
import assert from 'node:assert/strict';
import {initialRenderScale, measuredSlowScale, tuneRenderScale} from '../world3d/src/render-budget.ts';
test('capable desktop and phone start at the full previous render quality',()=>{
 assert.deepEqual(initialRenderScale(1280,800,2,false),{top:1.75,ratio:1.5});
 assert.deepEqual(initialRenderScale(393,852,3,true),{top:1.5,ratio:1.25});
});
test('pixel budget is invoked only by measured slow-device path, not a mandatory quality cap',()=>{
 assert.equal(measuredSlowScale(1280,800,1.5,false),1.25);
 assert.equal(measuredSlowScale(393,852,1.25,true),1.25);
 assert(measuredSlowScale(1920,1080,1.5,false)<1.5);
});
test('moderate slowness needs two windows, strong performance three',()=>{
 let r=tuneRenderScale(1.25,1.75,28,false,0,0);
 assert.equal(r.ratio,1.25);r=tuneRenderScale(r.ratio,1.75,28,false,r.slow,r.fast);
 assert(r.ratio<1.25);
 let t={ratio:1,slow:0,fast:0};
 for(let i=0;i<2;i++)t=tuneRenderScale(t.ratio,1.75,15,false,t.slow,t.fast);
 assert.equal(t.ratio,1);t=tuneRenderScale(t.ratio,1.75,15,false,t.slow,t.fast);assert(t.ratio>1);
});
test('no quality upgrades mid-journey, strong fallback remains',()=>{
 assert.equal(tuneRenderScale(1,1.75,15,true,0,2).ratio,1);
 assert.equal(tuneRenderScale(1.5,1.75,1200,false,0,0).ratio,.6);
});
