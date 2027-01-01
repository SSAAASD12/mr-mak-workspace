// One place for every colour the arena wears.
//
// The authored direction is city-driver/STYLE.md; this object is its executable
// form. The arena module ships its own hard-coded numbers, so the contract is
// applied to the built group after the module has run rather than by editing the
// module: that file is the arena agent's, and a local edit would be silently
// replaced the next time they ship. `?style=raw` turns the whole thing off so a
// capture can show what a style change did.
export const STYLE_CONTRACT = {
    version: 1,
    source: 'city-driver/STYLE.md - authored direction, no reference image sampled',
    get locked() {
        try { return !/[?&]style=raw/.test(location.search); } catch (e) { return true; }
    },
    arena: {
        stoneLit: 15258546, wallLit: 16247250, wallFlat: 12568271, wallShadow: 11569763,
        wallShadowFlat: 10255452, podiumTint: 13806464, podiumFlat: 13806464, recess: 3023897,
        stoneWarm: 10123092, timberTint: 10123864, timberFlat: 4864554, sandTint: 16248022,
        sandFlat: 16774884, sandEmissiveFlat: 9075288, sandEmissiveTex: 2760984, tile: 12560511,
    },
    lights: { sun: 16773852, sky: 14674165, ground: 13215864 },
    crowd: {
        roles: ['cloth.mid', 'cloth.cold', 'cloth.mid', 'stone.shadow', 'skin', 'timber.dark', 'terracotta'],
        palette: [7035454, 4874042, 7035454, 9340530, 13148286, 4862240, 11814703],
    },
};

// what the module ships, in the order it ships it: the key is the old colour and
// the value is the role it becomes
const MATERIAL_ROLES = {
    15258546: 'arena.stoneLit', 16247250: 'arena.wallLit', 12568271: 'arena.wallFlat',
    11569763: 'arena.wallShadow', 10255452: 'arena.wallShadowFlat', 13806464: 'arena.podiumTint',
    3023897: 'arena.recess', 10123092: 'arena.stoneWarm', 10123864: 'arena.timberTint',
    4864554: 'arena.timberFlat', 16248022: 'arena.sandTint', 16774884: 'arena.sandFlat',
    12560511: 'arena.tile', 16773852: 'lights.sun', 14674165: 'lights.sky', 13215864: 'lights.ground',
};
// the module's ten crowd hues, in its own order: index i becomes palette[i % 7],
// so the seeded per-instance assignment and every position survive untouched
const OLD_CROWD = [0x8a3f34, 0x3f5470, 0x6b6142, 0x9c7a45, 0x4a4a52, 0x7a4a5e, 0x2f5a4e, 0xa8845c, 0x5a3a2a, 0x8f8a7a];

function roleValue(role) {
    const [g, k] = role.split('.');
    return STYLE_CONTRACT[g] && STYLE_CONTRACT[g][k];
}

export function applyStyleContract(THREE, group) {
    if (!group) return { locked: false, mapped: 0, crowd: 0 };
    if (!STYLE_CONTRACT.locked) return { locked: false, mapped: 0, crowd: 0 };
    let mapped = 0;
    group.traverse((o) => {
        if (!o.isMesh && !o.isLight) return;
        const mats = o.isLight ? [o] : (Array.isArray(o.material) ? o.material : [o.material]);
        for (const m of mats) {
            if (!m || !m.color) continue;
            const role = MATERIAL_ROLES[m.color.getHex()];
            const v = role && roleValue(role);
            if (typeof v === 'number') { m.color.setHex(v); mapped++; }
        }
    });
    let crowd = null, crowdMapped = 0;
    group.traverse((o) => { if (o.isInstancedMesh && o.count >= 1000 && !crowd) crowd = o; });
    if (crowd && crowd.instanceColor) {
        const c = new THREE.Color();
        const pal = STYLE_CONTRACT.crowd.palette;
        for (let i = 0; i < crowd.count; i++) {
            crowd.getColorAt(i, c);
            const old = c.getHex();
            const idx = OLD_CROWD.indexOf(old);
            if (idx < 0) continue;
            c.setHex(pal[idx % pal.length]);
            crowd.setColorAt(i, c);
            crowdMapped++;
        }
        crowd.instanceColor.needsUpdate = true;
    }
    return { locked: true, mapped, crowd: crowdMapped };
}
