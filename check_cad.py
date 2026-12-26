import itertools
import sys

import gmsh


def overlaps(path, smallest=1.0):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(path)
    gmsh.model.occ.synchronize()
    solids = [t for _, t in gmsh.model.getEntities(3)]
    names = {t: gmsh.model.getEntityName(3, t).split("/")[-1] or f"part {t}" for t in solids}
    boxes = {t: gmsh.model.getBoundingBox(3, t) for t in solids}
    found = []
    for a, b in itertools.combinations(solids, 2):
        p, q = boxes[a], boxes[b]
        if any(p[k] >= q[k + 3] - 1e-3 or q[k] >= p[k + 3] - 1e-3 for k in range(3)):
            continue
        common, _ = gmsh.model.occ.intersect([(3, a)], [(3, b)], removeObject=False, removeTool=False)
        volume = sum(gmsh.model.occ.getMass(3, t) for d, t in common if d == 3)
        gmsh.model.occ.remove(common, recursive=True)
        if volume > smallest:
            found.append((names[a], names[b], volume))
    gmsh.finalize()
    return found


if __name__ == "__main__":
    for a, b, volume in overlaps(sys.argv[1] if len(sys.argv) > 1 else "cad/aerotrim-pod.step"):
        print(f"{a} and {b} share {volume:,.0f} mm3")
