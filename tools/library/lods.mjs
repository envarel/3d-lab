// Preserve node hierarchies, skins and animation samplers. Collapse edges per material.
import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {MeshoptSimplifier as opt} from 'meshoptimizer';
import {join} from 'node:path';

const [folder, robot] = process.argv.slice(2);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
await opt.ready;
const start = robot ? 1 : 0;
for (let level = start+1; level <= 3; level++) {
    const doc = await io.read(join(folder, 'LOD'+start+'.glb'));
    const root = doc.getRoot();
    const previous = new Set();
    const ratio = (robot ? [1,1,.34,.14] : [1,.32,.13,.05])[level];
    for (const mesh of root.listMeshes()) {
        for (const p of mesh.listPrimitives()) {
            const pos = p.getAttribute('POSITION').getArray();
            const indices = p.getIndices();
            if (indices.getCount() < 36) continue;
            const target = 3*Math.max(4,Math.floor(indices.getCount()*ratio/3));
            const flags = ['Permissive','RegularizeLight'];
            if (mesh.getName().startsWith('Wash')) flags.push('LockBorder');
            const [idx] = opt.simplify(new Uint32Array(indices.getArray()),pos,3,target,
                [0,.012,.035,.08][level],flags);
            if (!idx.length || idx.length >= indices.getCount()) continue;
            const [remap, count] = opt.compactMesh(idx);
            previous.add(indices);
            p.setIndices(indices.clone().setArray(count<65535 ? new Uint16Array(idx) : idx));
            for (const sem of p.listSemantics()) {
                const attr = p.getAttribute(sem);
                const src = attr.getArray(), size = attr.getElementSize();
                const dst = new src.constructor(count*size);
                for (let i=0; i<remap.length; i++) {
                    if (remap[i] >= count) continue;
                    for (let j=0; j<size; j++) dst[remap[i]*size+j] = src[i*size+j];
                }
                previous.add(attr);
                p.setAttribute(sem,attr.clone().setArray(dst));
            }
        }
    }
    for (const a of previous) if (a.listParents().every(x=>x===root)) a.dispose();
    await io.write(join(folder,'LOD'+level+'.glb'),doc);
}
