# Optional STEP import proof (v0.7)
Use the installed CadQuery/OCCT kernel for exact source BRep, not reverse-engineered visual parametric shapes. CadQuery 2.7.0 used here; optional install python -m pip install '.[step]'. Source STEP must be licensed or owned/authorized. No upstream commercial part has been copied into this project.

    python -m engineering_studio cad inspect path/to/source.step
    python -m engineering_studio cad mesh path/to/source.step --mm-per-scene-unit 100 --tolerance-mm 0.03 --output outputs/source.obj

The initial adapter accepts one positive-volume valid solid only, explicitly rejects multi-solid input and requires coordinate scale. Uses installed CadQuery importers.importStep and native Shape.tessellate (https://cadquery.readthedocs.io/en/latest/importexport.html). Keep the original exact STEP as authoritative; rendering uses a tessellated OBJ, not exact curves. The adapter checks oriented closed topology, less than 1% volume difference, sampled bounds within twice requested tolerance and writes a JSON provenance/scale report. This is not global Hausdorff, dimension-by-dimension, clearance, contact or fit certification. Separate assembly BRep import/mating, detailed gear contact and tolerance checks remain v0.8 work. The known original metric sleeve round trip and native Blender import were tested, not arbitrary source units or a large assembly.
