const validator = require("gltf-validator"),
  fs = require("node:fs");
(async () => {
  for (const file of ["light.glb", "portrait.glb"]) {
    const { issues } = await validator.validateBytes(
      new Uint8Array(fs.readFileSync(file)),
    );
    console.log(
      file,
      issues.numErrors,
      issues.numWarnings,
      issues.messages.slice(0, 3),
    );
    if (issues.numErrors || issues.numWarnings) process.exitCode = 1;
  }
})();
