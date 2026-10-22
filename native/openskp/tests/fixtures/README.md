`modern_2025.skp` is OpenSKP's `packages/python/tests/fixtures/SU_File.skp`,
copied unchanged from commit `13ae161fa0108647a04ad5730776120bb6fe8c83`.
Source: https://github.com/iamahsanmehmood/openskp/tree/13ae161fa0108647a04ad5730776120bb6fe8c83/packages/python/tests/fixtures

Upstream MIT notice is retained in `importers/openskp/licenses/OpenSKP.txt`.
The sample exercises the modern VFF reader; it has 32 root faces and no component definitions.

`topology.skp` is a project-created synthetic fixture (a face with a hole and two
shared instances). `topology-baselines.json` contains historical expected geometry
and material values; `tint-baselines.json` contains sparse pixel samples from the
project sofa model. These are test data, not SDK code or SDK libraries. All tests
use these saved references without loading or requiring the SketchUp SDK.
