import fs from 'node:fs';
import { strict as assert } from 'node:assert';
import validator from 'gltf-validator';

const metrics=JSON.parse(fs.readFileSync('geometry.json'));
const limits=JSON.parse(fs.readFileSync('targets.json')).review;
const report={};
for(const [lod, geometry] of Object.entries(metrics)){
  const bytes=fs.readFileSync('uliya-'+lod+'.glb');
  const {issues,info}=await validator.validateBytes(bytes);
  console.log(lod,issues.numErrors,issues.numWarnings,issues.messages.slice(0,2));
  assert.equal(issues.numErrors,0);
  assert.equal(issues.numWarnings,0);
  assert.equal(bytes.length,geometry.bytes);
  assert.equal(info.totalTriangleCount,geometry.triangles);
  assert.equal(info.totalVertexCount,geometry.vertices);
  assert.equal(info.materialCount,1);
  assert.equal(info.drawCallCount,2);
  assert.equal(info.hasTextures,true);
  assert.equal(info.resources.filter(r=>r.mimeType==='image/jpeg').length,3);
  report[lod]={version:validator.version(),issues};
}
assert(metrics.small.bytes<limits.maxMobileMiB*1024**2);
assert(metrics.small.triangles<limits.maxMobileTriangles);
fs.writeFileSync('validation.json',JSON.stringify(report,null,2)+'\n');
